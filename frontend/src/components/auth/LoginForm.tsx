import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { api } from '../../lib/api';
import { getRoleLandingPage } from '../../App';
import { Eye, EyeOff, Loader2 } from 'lucide-react';
import { useLanguage } from '../../contexts/LanguageContext';

export function LoginForm() {
  const { t } = useLanguage();
 const [email, setEmail] = useState('');
 const [password, setPassword] = useState('');
 const [showPassword, setShowPassword] = useState(false);
 const [error, setError] = useState('');
 const [isLoading, setIsLoading] = useState(false);
 
 const { login } = useAuth();
 const navigate = useNavigate();

 const handleSubmit = async (e: React.FormEvent) => {
 e.preventDefault();
 setError('');
 setIsLoading(true);

 try {
 const formData = new URLSearchParams();
 formData.append('username', email.trim().toLowerCase());
 formData.append('password', password);

 const res = await api.post('/auth/login', formData, {
 headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
 });
 
 const { access_token } = res.data;
 
 const userRes = await api.get('/auth/me', {
 headers: { Authorization: 'Bearer ' + access_token}
 });

 login(access_token, userRes.data);
 navigate(getRoleLandingPage(userRes.data.role), { replace: true });
 } catch (error) {
 const e = error as { response?: { status?: number; data?: { detail?: string } } };
 if (!e.response) {
 setError(t('err.backendUnavailable'));
 return;
 }
 const data = e.response.data;
 if (data && data.detail && typeof data.detail === 'string') {
 setError(data.detail);
 } else if (e.response.status === 401) {
 setError(t('err.invalidCredentials'));
 } else {
 setError('An unexpected error occurred. Please try again.');
 }
 } finally {
 setIsLoading(false);
 }
 };

 return (
 <div className="w-full max-w-sm mx-auto flex flex-col justify-center flex-1 my-auto pb-4">
 <h2 className="text-3xl font-bold text-ink-900 mb-2 text-center md:text-left">{t('auth.signIn')}</h2>
 <p className="text-ink-500 mb-8 text-sm text-center md:text-left">
 Access your requests, services, and profile anytime, anywhere.
 </p>

 {error && (
 <div className="mb-6 p-4 bg-red-50 text-red-700 rounded-2xl border border-red-100 text-sm">
 {error}
 </div>
 )}

 <form onSubmit={handleSubmit} className="space-y-5" data-testid="login-form">
 <div>
 <label className="block text-sm font-semibold text-ink-900 mb-2">{t('auth.yourEmail')}</label>
 <input
 type="email"
 required
 data-testid="login-email-input"
 value={email}
 onChange={(e) => setEmail(e.target.value)}
 className="w-full px-4 py-3 bg-ink-50/50 rounded-2xl border border-ink-100 focus:bg-white focus:border-ink-900 focus:ring-4 focus:ring-ink-900/10 outline-none transition-all placeholder:text-ink-400 text-ink-900"
 placeholder={t('auth.emailPlaceholder')}
 />
 </div>

 <div>
 <label className="block text-sm font-semibold text-ink-900 mb-2">{t('auth.password')}</label>
 <div className="relative">
 <input
 type={showPassword ? "text" : "password"}
 required
 data-testid="login-password-input"
 value={password}
 onChange={(e) => setPassword(e.target.value)}
 className="w-full px-4 py-3 bg-ink-50/50 rounded-2xl border border-ink-100 focus:bg-white focus:border-ink-900 focus:ring-4 focus:ring-ink-900/10 outline-none transition-all placeholder:text-ink-400 text-ink-900 pr-10"
 placeholder="••••••••••"
 />
 <button
 type="button"
 onClick={() => setShowPassword(!showPassword)}
 className="absolute right-4 top-1/2 -translate-y-1/2 text-ink-400 hover:text-ink-600 transition-colors"
 >
 {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
 </button>
 </div>
 <div className="mt-2 text-right">
 <Link to="/forgot-password" className="text-sm font-semibold text-ink-900 hover:text-ink-900 transition-colors">
 Forgot Password?
 </Link>
 </div>
 </div>

 <button
 type="submit"
 disabled={isLoading}
 data-testid="login-submit-button"
 className="w-full bg-ink-900 hover:bg-ink-800 text-white font-semibold py-3.5 rounded-2xl transition-all disabled:opacity-70 disabled:cursor-not-allowed flex items-center justify-center gap-2 mt-4"
 >
 {isLoading && <Loader2 size={18} className="animate-spin" />}
 {isLoading ? 'Signing in...' : 'Sign in'}
 </button>
 </form>

 </div>
 );
}
