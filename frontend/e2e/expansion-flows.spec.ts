import { test, expect } from '@playwright/test';
import { API_BASE, PASSWORD, computeRazorpaySignature, getBearerToken } from './test-helpers';

const CITIZEN_EMAIL = 'citizen.anand@test.com';
const EMP_EMAIL = 'employee1.ernakulam@akshaya.test';
const ADMIN_EMAIL = 'admin.kaloor@akshaya.test';

const SAMPLE_PDF = Buffer.from('%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF\n');

function nextWorkingDayIso(): string {
  const d = new Date();
  d.setDate(d.getDate() + 1);
  while (d.getDay() === 0) {
    d.setDate(d.getDate() + 1);
  }
  return d.toISOString().slice(0, 10);
}

async function mustOk(res: Response, label: string) {
  if (!res.ok) {
    throw new Error(`${label} failed (${res.status}): ${await res.text()}`);
  }
  return res.json();
}

async function uploadRequiredDocs(
  reqId: string,
  serviceId: string,
  citToken: string
): Promise<string[]> {
  const srv = await mustOk(
    await fetch(`${API_BASE}/services/${serviceId}`, {
      headers: { Authorization: `Bearer ${citToken}` },
    }),
    'get-service'
  );
  const uploadedIds: string[] = [];
  for (const reqDoc of srv.document_requirements || []) {
    if (reqDoc.requirement_type === 'REQUIRED' || reqDoc.is_required) {
      const fd = new FormData();
      fd.append('requirement_id', reqDoc.id);
      fd.append('file', new Blob([SAMPLE_PDF], { type: 'application/pdf' }), 'doc.pdf');
      const up = await mustOk(
        await fetch(`${API_BASE}/requests/${reqId}/documents`, {
          method: 'POST',
          headers: { Authorization: `Bearer ${citToken}` },
          body: fd,
        }),
        'upload-doc'
      );
      uploadedIds.push(up.id);
    }
  }
  return uploadedIds;
}

test.describe('SAHAYA Expansion E2E Flows', () => {
  test('1. Citizen request to completion with payment + 4. Public tracking + 5. QR certificate verification', async ({
    page,
  }) => {
    const citToken = await getBearerToken(CITIZEN_EMAIL, PASSWORD);
    const empToken = await getBearerToken(EMP_EMAIL, PASSWORD);

    // Get services & centres
    const srvRes = await fetch(`${API_BASE}/services/`, {
      headers: { Authorization: `Bearer ${citToken}` },
    });
    const services = await srvRes.json();
    const paidService =
      services.find((s: { base_fee: string | number | null }) => Number(s.base_fee || 0) > 0) ||
      services[0];

    const centreRes = await fetch(`${API_BASE}/services/${paidService.id}/centres`, {
      headers: { Authorization: `Bearer ${citToken}` },
    });
    const centres = await centreRes.json();
    const centre =
      centres.find((c: { code: string }) => c.code === 'AKC_EKM_01') || centres[0];

    // Citizen creates & submits request
    const reqRes = await fetch(`${API_BASE}/requests/`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${citToken}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ service_id: paidService.id }),
    });
    expect(reqRes.status).toBe(201);
    const reqData = await reqRes.json();
    const reqId = reqData.id;
    const trackingCode = reqData.tracking_code;
    expect(trackingCode).toMatch(/^SHY-/);

    await mustOk(
      await fetch(`${API_BASE}/requests/${reqId}/select-centre`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${citToken}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ centre_id: centre.id }),
      }),
      'select-centre'
    );
    await uploadRequiredDocs(reqId, paidService.id, citToken);
    await mustOk(
      await fetch(`${API_BASE}/requests/${reqId}/submit`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${citToken}` },
      }),
      'submit'
    );

    // Employee accepts, reviews, approves docs, marks ready, starts processing, requests payment
    await mustOk(
      await fetch(`${API_BASE}/requests/${reqId}/accept`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${empToken}` },
      }),
      'accept'
    );
    await mustOk(
      await fetch(`${API_BASE}/requests/${reqId}/start-review`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${empToken}` },
      }),
      'start-review'
    );
    await mustOk(
      await fetch(`${API_BASE}/requests/${reqId}/documents/approve-all`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${empToken}` },
      }),
      'approve-all'
    );
    await mustOk(
      await fetch(`${API_BASE}/requests/${reqId}/mark-ready`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${empToken}` },
      }),
      'mark-ready'
    );
    await mustOk(
      await fetch(`${API_BASE}/requests/${reqId}/start-processing`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${empToken}` },
      }),
      'start-processing'
    );
    const payment = await mustOk(
      await fetch(`${API_BASE}/requests/${reqId}/request-payment`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${empToken}` },
      }),
      'request-payment'
    );

    // Citizen completes payment (mock or razorpay-verify)
    const orderRes = await fetch(
      `${API_BASE}/requests/${reqId}/payments/${payment.id}/razorpay-order`,
      { method: 'POST', headers: { Authorization: `Bearer ${citToken}` } }
    );
    if (orderRes.ok) {
      const orderData = await orderRes.json();
      const paymentId = `pay_e2e_${Date.now()}`;
      const sig = computeRazorpaySignature(orderData.order_id, paymentId);
      await fetch(`${API_BASE}/requests/${reqId}/payments/${payment.id}/razorpay-verify`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${citToken}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({
          razorpay_order_id: orderData.order_id,
          razorpay_payment_id: paymentId,
          razorpay_signature: sig,
        }),
      });
    } else {
      await fetch(`${API_BASE}/requests/${reqId}/payments/${payment.id}/confirm`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${citToken}` },
      });
    }

    // Employee completes request & uploads certificate
    const compRes = await fetch(`${API_BASE}/requests/${reqId}/complete`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${empToken}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ remarks: 'E2E Completed' }),
    });
    expect(compRes.status).toBe(200);

    const form = new FormData();
    form.append('file', new Blob([SAMPLE_PDF], { type: 'application/pdf' }), 'cert.pdf');
    const certRes = await fetch(`${API_BASE}/requests/${reqId}/output/certificate`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${empToken}` },
      body: form,
    });
    expect(certRes.status).toBe(200);
    const certData = await certRes.json();
    const vCode = certData.verification_code;
    expect(vCode).toMatch(/^VRF-/);

    // 4. Public Tracking UI (no login!)
    await page.goto('/track');
    await page.fill('input[placeholder*="tracking code" i]', trackingCode);
    await page.click('button:has-text("Track")');
    await expect(page.getByText(paidService.name)).toBeVisible();
    await expect(page.locator('span').filter({ hasText: 'Completed' })).toBeVisible();
    await expect(page.locator('body')).not.toContainText('Anand Chandran');

    // 5. Public Certificate Verification UI (no login!)
    await page.goto(`/verify/${vCode}`);
    await expect(page.getByText('Issued Through SAHAYA', { exact: true })).toBeVisible();
    await expect(
      page.getByText('does not replace official government verification')
    ).toBeVisible();
  });

  test('2. Staff-allotted visit slot with citizen postponement', async ({ page }) => {
    const citToken = await getBearerToken(CITIZEN_EMAIL, PASSWORD);
    const empToken = await getBearerToken(EMP_EMAIL, PASSWORD);
    const adminToken = await getBearerToken(ADMIN_EMAIL, PASSWORD);

    const empMe = await (
      await fetch(`${API_BASE}/auth/me`, { headers: { Authorization: `Bearer ${empToken}` } })
    ).json();

    // Find or create a service with an interaction requirement
    const srvRes = await fetch(`${API_BASE}/services/`, {
      headers: { Authorization: `Bearer ${citToken}` },
    });
    const services = await srvRes.json();
    let targetSrv = null;
    let reqItem = null;
    for (const s of services) {
      const det = await (
        await fetch(`${API_BASE}/services/${s.id}`, {
          headers: { Authorization: `Bearer ${citToken}` },
        })
      ).json();
      if (det.interaction_requirements && det.interaction_requirements.length > 0) {
        targetSrv = det;
        reqItem = det.interaction_requirements[0];
        break;
      }
    }
    test.skip(!targetSrv || !reqItem, 'No service with interaction requirement seeded');

    const centres = await (
      await fetch(`${API_BASE}/services/${targetSrv.id}/centres`, {
        headers: { Authorization: `Bearer ${citToken}` },
      })
    ).json();
    const centre =
      centres.find((c: { code: string }) => c.code === 'AKC_EKM_01') || centres[0];

    // Ensure slot settings allow Mon-Sat 09:30-17:00
    await fetch(`${API_BASE}/centres/${centre.id}/slot-settings`, {
      method: 'PUT',
      headers: { Authorization: `Bearer ${adminToken}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        working_days: [0, 1, 2, 3, 4, 5],
        start_time: '09:30:00',
        end_time: '17:00:00',
        slot_length_minutes: 15,
      }),
    });

    const rReq = await (
      await fetch(`${API_BASE}/requests/`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${citToken}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ service_id: targetSrv.id }),
      })
    ).json();
    await mustOk(
      await fetch(`${API_BASE}/requests/${rReq.id}/select-centre`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${citToken}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ centre_id: centre.id }),
      }),
      'select-centre-2'
    );
    await uploadRequiredDocs(rReq.id, targetSrv.id, citToken);
    await mustOk(
      await fetch(`${API_BASE}/requests/${rReq.id}/submit`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${citToken}` },
      }),
      'submit-2'
    );
    await mustOk(
      await fetch(`${API_BASE}/requests/${rReq.id}/accept`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${empToken}` },
      }),
      'accept-2'
    );
    await mustOk(
      await fetch(`${API_BASE}/requests/${rReq.id}/start-review`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${empToken}` },
      }),
      'start-review-2'
    );
    const rInt = await mustOk(
      await fetch(`${API_BASE}/requests/${rReq.id}/require-interaction`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${empToken}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ requirement_id: reqItem.id, reason: 'E2E Visit' }),
      }),
      'require-interaction-2'
    );

    // Staff allots slot
    const allotRes = await fetch(`${API_BASE}/requests/${rReq.id}/interactions/allot-slot`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${empToken}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        interaction_id: rInt.id,
        slot_date: nextWorkingDayIso(),
        start_time: '10:30:00',
        attending_staff_id: empMe.id,
      }),
    });
    await mustOk(allotRes, 'allot-slot');

    // Citizen logs in via UI, views allotted slot & postpones
    await page.goto('/login');
    const loginForm = page.locator('[data-testid="login-form"]:visible');
    await loginForm.locator('input[type="email"]').fill(CITIZEN_EMAIL);
    await loginForm.locator('input[type="password"]').fill(PASSWORD);
    await loginForm.locator('button[type="submit"]').click();
    await page.waitForURL('**/dashboard');

    await page.goto(`/requests/${rReq.id}`);
    await expect(page.getByText('Attending Staff:')).toBeVisible();
    await expect(page.getByText('Postponements used: 0 / 3')).toBeVisible();
    await page.click('button:has-text("Postpone Visit")');
    await expect(
      page.getByText('Awaiting centre staff to allot your visit slot.')
    ).toBeVisible();
  });

  test('3. Family profile with vault reuse', async ({ page }) => {
    await page.goto('/login');
    const loginForm = page.locator('[data-testid="login-form"]:visible');
    await loginForm.locator('input[type="email"]').fill(CITIZEN_EMAIL);
    await loginForm.locator('input[type="password"]').fill(PASSWORD);
    await loginForm.locator('button[type="submit"]').click();
    await page.waitForURL('**/dashboard');

    await page.goto('/vault');
    await expect(page.getByText('Family Profiles')).toBeVisible();
    const memberName = `E2E Member ${Date.now()}`;
    await page.locator('form input[type="text"]').first().fill(memberName);
    await page.click('button:has-text("Add Family Member")');
    await expect(page.getByText(memberName, { exact: true })).toBeVisible();

    // Upload a PDF to the Private Document Vault
    await page.fill('input[placeholder*="Aadhaar" i]', 'Aadhaar');
    await page.setInputFiles('input[type="file"]', {
      name: 'aadhaar-e2e.pdf',
      mimeType: 'application/pdf',
      buffer: SAMPLE_PDF,
    });
    await page.click('button:has-text("Upload to Vault")');
    await expect(page.getByText('aadhaar-e2e.pdf').first()).toBeVisible();

    // Reuse family member & vault document in a new request via API/UI
    const citToken = await getBearerToken(CITIZEN_EMAIL, PASSWORD);
    const members = await mustOk(
      await fetch(`${API_BASE}/family-members/`, {
        headers: { Authorization: `Bearer ${citToken}` },
      }),
      'list-family-members'
    );
    const createdMember = members.find((m: { full_name: string }) => m.full_name === memberName);
    expect(createdMember).toBeTruthy();

    const vaultList = await mustOk(
      await fetch(`${API_BASE}/vault/documents`, {
        headers: { Authorization: `Bearer ${citToken}` },
      }),
      'list-vault'
    );
    const uploadedDoc = vaultList.items.find(
      (d: { original_filename: string }) => d.original_filename === 'aadhaar-e2e.pdf'
    );
    expect(uploadedDoc).toBeTruthy();

    const services = await mustOk(
      await fetch(`${API_BASE}/services/`, { headers: { Authorization: `Bearer ${citToken}` } }),
      'list-services'
    );
    let srvWithReq = null;
    let docReq = null;
    for (const s of services) {
      const det = await mustOk(
        await fetch(`${API_BASE}/services/${s.id}`, {
          headers: { Authorization: `Bearer ${citToken}` },
        }),
        'get-service'
      );
      if (det.document_requirements?.length > 0) {
        srvWithReq = det;
        docReq = det.document_requirements[0];
        break;
      }
    }
    expect(srvWithReq).toBeTruthy();

    const newReq = await mustOk(
      await fetch(`${API_BASE}/requests/`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${citToken}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ service_id: srvWithReq.id, family_member_id: createdMember.id }),
      }),
      'create-family-request'
    );
    expect(newReq.applicant_snapshot.full_name).toBe(memberName);

    const attached = await mustOk(
      await fetch(`${API_BASE}/requests/${newReq.id}/documents/attach-from-vault`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${citToken}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ requirement_id: docReq.id, vault_document_id: uploadedDoc.id }),
      }),
      'attach-from-vault'
    );

    // Delete from vault & verify request still has its copied document
    const delRes = await fetch(`${API_BASE}/vault/documents/${uploadedDoc.id}`, {
      method: 'DELETE',
      headers: { Authorization: `Bearer ${citToken}` },
    });
    expect(delRes.status).toBe(204);

    const dlRes = await fetch(
      `${API_BASE}/requests/${newReq.id}/documents/${attached.id}/download`,
      { headers: { Authorization: `Bearer ${citToken}` } }
    );
    expect(dlRes.status).toBe(200);
  });
});
