import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { motion } from 'framer-motion';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Loader2, Check, Shield, Lock } from 'lucide-react';
import { toast } from 'sonner';
import PoweredBy from '../components/PoweredBy';

export default function RegisterPage() {
  const navigate = useNavigate();
  const { register } = useAuth();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({ name: '', email: '', password: '' });

  // Helper function to extract error message from API response
  const getErrorMessage = (error) => {
    const detail = error.response?.data?.detail;
    
    // If detail is an array (Pydantic validation errors)
    if (Array.isArray(detail)) {
      // Extract the message from the first validation error
      return detail[0]?.msg || 'Validation failed';
    }
    
    // If detail is a string, return it directly
    if (typeof detail === 'string') {
      return detail;
    }
    
    // Fallback error message
    return 'Registration failed';
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (formData.password.length < 6) {
      toast.error('Password must be at least 6 characters');
      return;
    }
    
    setLoading(true);
    
    try {
      await register(formData.name, formData.email, formData.password);
      toast.success('Account created successfully!');
      navigate('/');
    } catch (error) {
      toast.error(getErrorMessage(error));
    } finally {
      setLoading(false);
    }
  };

  const benefits = [
    '50 free credits to get started',
    'Access to all AI models',
    'Code & marketing solutions',
    'Image generation included',
    'AES-256 encryption',
    'Cancel anytime, no strings attached'
  ];

  return (
    <div className="min-h-screen bg-background grid lg:grid-cols-2">
      {/* Left Panel - Benefits */}
      <div className="hidden lg:flex flex-col justify-between p-12 bg-card border-r">
        <div>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4 }}
          >
            <h1 className="text-4xl font-display font-bold tracking-tight mb-2">
              Start building with Nive AI
            </h1>
            <p className="text-base text-muted-foreground">
              Join thousands of developers and marketers
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4, delay: 0.1 }}
            className="mt-16 space-y-4"
          >
            {benefits.map((benefit, i) => (
              <div key={i} className="flex items-start gap-3">
                <div className="flex-shrink-0 w-5 h-5 rounded-full bg-primary/10 flex items-center justify-center mt-0.5">
                  <Check className="w-3 h-3 text-primary" />
                </div>
                <p className="text-sm text-foreground">{benefit}</p>
              </div>
            ))}
          </motion.div>

          <div className="mt-12 p-6 rounded-2xl bg-secondary/40 border">
            <p className="text-sm text-muted-foreground mb-2">Trusted by professionals</p>
            <p className="text-2xl font-display font-semibold">10,000+ users</p>
            <p className="text-xs text-muted-foreground mt-1">and growing every day</p>
          </div>
        </div>

        <PoweredBy className="mt-auto" />
      </div>

      {/* Right Panel - Form */}
      <div className="flex items-center justify-center p-6 lg:p-12">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.2 }}
          className="w-full max-w-md"
        >
          {/* Mobile Logo */}
          <div className="lg:hidden mb-8">
            <h1 className="text-3xl font-display font-bold tracking-tight">Nive AI</h1>
            <p className="text-sm text-muted-foreground mt-1">Create your account</p>
          </div>

          <Card className="border shadow-premium">
            <CardHeader className="space-y-1">
              <CardTitle className="text-2xl font-display">Create account</CardTitle>
              <CardDescription>
                Get started with 50 free credits
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit} className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="name">Full name</Label>
                  <Input
                    id="name"
                    placeholder="John Doe"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    required
                    disabled={loading}
                    className="focus-ring"
                    data-testid="register-name-input"
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="email">Email</Label>
                  <Input
                    id="email"
                    type="email"
                    placeholder="you@example.com"
                    value={formData.email}
                    onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                    required
                    disabled={loading}
                    className="focus-ring"
                    data-testid="register-email-input"
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="password">Password</Label>
                  <Input
                    id="password"
                    type="password"
                    placeholder="At least 6 characters"
                    value={formData.password}
                    onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                    required
                    disabled={loading}
                    className="focus-ring"
                    data-testid="register-password-input"
                    minLength={6}
                  />
                  <p className="text-xs text-muted-foreground">
                    Must be at least 6 characters long
                  </p>
                </div>

                <Button
                  type="submit"
                  className="w-full btn-press"
                  disabled={loading}
                  data-testid="register-submit-button"
                >
                  {loading ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Creating account...
                    </>
                  ) : (
                    'Create account'
                  )}
                </Button>
              </form>

              <div className="mt-6 text-center text-sm">
                <span className="text-muted-foreground">Already have an account? </span>
                <Link to="/login" className="text-primary hover:underline font-medium">
                  Sign in
                </Link>
              </div>

              <div className="mt-6 pt-6 border-t space-y-4">
                <div className="flex items-center justify-center gap-6 text-xs text-muted-foreground">
                  <div className="flex items-center gap-1.5">
                    <Shield className="w-3.5 h-3.5 text-primary" />
                    <span>AES-256 Encryption</span>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <Lock className="w-3.5 h-3.5 text-primary" />
                    <span>Argon2 Hashing</span>
                  </div>
                </div>
                <p className="text-xs text-center text-muted-foreground">
                  By creating an account, you agree to our Terms of Service and Privacy Policy
                </p>
              </div>
            </CardContent>
          </Card>

          {/* Mobile Powered By */}
          <div className="lg:hidden mt-8">
            <PoweredBy className="justify-center" />
          </div>
        </motion.div>
      </div>
    </div>
  );
}
