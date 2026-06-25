import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Textarea } from './ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { Globe, Mail, Loader2, CheckCircle2, Building, CreditCard, Users, Target } from 'lucide-react';
import { toast } from 'sonner';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const COUNTRIES = [
  'United States', 'United Kingdom', 'Canada', 'Australia', 'Germany', 'France', 
  'Singapore', 'United Arab Emirates', 'Saudi Arabia', 'Japan', 'South Korea',
  'Netherlands', 'Switzerland', 'Sweden', 'Norway', 'Denmark', 'Belgium', 'Austria',
  'Spain', 'Italy', 'Other'
];

const COMPANY_SIZES = [
  'Solo (Just me)',
  'Small team (2-10)',
  'Medium (11-50)',
  'Large (51-200)',
  'Enterprise (200+)'
];

const USE_CASES = [
  'Software Development',
  'Marketing & Content',
  'Both Code & Marketing',
  'Image Generation',
  'Research & Analysis',
  'Other'
];

const PLANS = [
  'Free Trial First',
  'Pro Plan ($49/month)',
  'Unlimited Plan ($199/month)',
  'Custom Enterprise'
];

export default function InternationalInquiryForm() {
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    country: '',
    company: '',
    companySize: '',
    useCase: '',
    interestedPlan: '',
    monthlyBudget: '',
    message: ''
  });

  const [errors, setErrors] = useState({});

  const validateForm = () => {
    const newErrors = {};
    
    if (!formData.name.trim()) newErrors.name = 'Name is required';
    if (!formData.email.trim()) newErrors.email = 'Email is required';
    if (!formData.email.includes('@')) newErrors.email = 'Invalid email';
    if (!formData.country) newErrors.country = 'Please select your country';
    if (!formData.useCase) newErrors.useCase = 'Please select your use case';
    if (!formData.interestedPlan) newErrors.interestedPlan = 'Please select a plan';

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) {
      toast.error('Please fill all required fields');
      return;
    }

    setLoading(true);
    
    try {
      await axios.post(`${API}/inquiries/international`, {
        ...formData,
        additionalInfo: {
          companySize: formData.companySize,
          useCase: formData.useCase,
          interestedPlan: formData.interestedPlan,
          monthlyBudget: formData.monthlyBudget
        }
      });
      
      setSubmitted(true);
      toast.success('Inquiry submitted! Our team will contact you within 24 hours.');
      
      setTimeout(() => {
        setOpen(false);
        setSubmitted(false);
        setFormData({
          name: '', email: '', country: '', company: '', companySize: '',
          useCase: '', interestedPlan: '', monthlyBudget: '', message: ''
        });
        setErrors({});
      }, 3000);
    } catch (error) {
      console.error('Inquiry submission error:', error);
      toast.error(error.response?.data?.detail || 'Failed to submit inquiry. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <motion.div
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          className="w-full"
        >
          <Button
            variant="outline"
            size="lg"
            className="w-full group relative overflow-hidden border-2 border-primary/30 hover:border-primary/60 bg-primary/5 hover:bg-primary/10 shadow-lg hover:shadow-xl transition-all duration-300"
            data-testid="international-inquiry-button"
          >
            <div className="absolute inset-0 bg-gradient-to-r from-primary/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
            <div className="relative flex items-center justify-center gap-3 w-full">
              <div className="p-2 rounded-lg bg-primary/20 group-hover:bg-primary/30 transition-colors">
                <Globe className="h-5 w-5 text-primary group-hover:rotate-12 transition-transform duration-300" />
              </div>
              <div className="text-left flex-1">
                <div className="font-semibold text-base">🌍 Outside India?</div>
                <div className="text-xs text-muted-foreground">Request International Payment Options</div>
              </div>
            </div>
          </Button>
        </motion.div>
      </DialogTrigger>
      
      <DialogContent className="sm:max-w-2xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-3 text-2xl font-display">
            <div className="p-2 rounded-xl bg-primary/10">
              <Globe className="h-6 w-6 text-primary" />
            </div>
            International Plan Request
          </DialogTitle>
          <DialogDescription className="text-base">
            Help us understand your needs so we can provide the best payment options for your region.
          </DialogDescription>
        </DialogHeader>
        
        <AnimatePresence mode="wait">
          {submitted ? (
            <motion.div
              key="success"
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              className="flex flex-col items-center justify-center py-12 text-center"
            >
              <motion.div
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ type: 'spring', duration: 0.6, delay: 0.2 }}
                className="mb-6 p-4 rounded-full bg-success/10"
              >
                <CheckCircle2 className="h-16 w-16 text-success" />
              </motion.div>
              <h3 className="text-2xl font-display font-bold mb-2">Thank You!</h3>
              <p className="text-muted-foreground mb-1">Your inquiry has been submitted successfully.</p>
              <p className="text-sm text-muted-foreground">We'll reach out within 24 hours with payment options.</p>
            </motion.div>
          ) : (
            <motion.form
              key="form"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onSubmit={handleSubmit}
              className="space-y-6 py-4"
            >
              {/* Personal Information */}
              <div className="space-y-4">
                <div className="flex items-center gap-2 pb-2 border-b">
                  <Mail className="h-4 w-4 text-primary" />
                  <h4 className="font-semibold text-sm">Contact Information</h4>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="name" className="text-sm font-medium">
                      Full Name <span className="text-destructive">*</span>
                    </Label>
                    <Input
                      id="name"
                      placeholder="John Doe"
                      value={formData.name}
                      onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                      disabled={loading}
                      className={errors.name ? 'border-destructive' : ''}
                      data-testid="inquiry-name-input"
                    />
                    {errors.name && <p className="text-xs text-destructive">{errors.name}</p>}
                  </div>
                  
                  <div className="space-y-2">
                    <Label htmlFor="email" className="text-sm font-medium">
                      Email Address <span className="text-destructive">*</span>
                    </Label>
                    <Input
                      id="email"
                      type="email"
                      placeholder="john@company.com"
                      value={formData.email}
                      onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                      disabled={loading}
                      className={errors.email ? 'border-destructive' : ''}
                      data-testid="inquiry-email-input"
                    />
                    {errors.email && <p className="text-xs text-destructive">{errors.email}</p>}
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="country" className="text-sm font-medium">
                      Country <span className="text-destructive">*</span>
                    </Label>
                    <Select value={formData.country} onValueChange={(value) => setFormData({ ...formData, country: value })} disabled={loading}>
                      <SelectTrigger className={errors.country ? 'border-destructive' : ''} data-testid="inquiry-country-select">
                        <SelectValue placeholder="Select your country" />
                      </SelectTrigger>
                      <SelectContent>
                        {COUNTRIES.map((country) => (
                          <SelectItem key={country} value={country}>{country}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    {errors.country && <p className="text-xs text-destructive">{errors.country}</p>}
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="company" className="text-sm font-medium">
                      Company Name <span className="text-muted-foreground text-xs">(Optional)</span>
                    </Label>
                    <Input
                      id="company"
                      placeholder="Acme Inc."
                      value={formData.company}
                      onChange={(e) => setFormData({ ...formData, company: e.target.value })}
                      disabled={loading}
                      data-testid="inquiry-company-input"
                    />
                  </div>
                </div>
              </div>

              {/* Business Information */}
              <div className="space-y-4">
                <div className="flex items-center gap-2 pb-2 border-b">
                  <Building className="h-4 w-4 text-primary" />
                  <h4 className="font-semibold text-sm">Business Details</h4>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="companySize" className="text-sm font-medium">
                      Team Size
                    </Label>
                    <Select value={formData.companySize} onValueChange={(value) => setFormData({ ...formData, companySize: value })} disabled={loading}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select team size" />
                      </SelectTrigger>
                      <SelectContent>
                        {COMPANY_SIZES.map((size) => (
                          <SelectItem key={size} value={size}>{size}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="useCase" className="text-sm font-medium">
                      Primary Use Case <span className="text-destructive">*</span>
                    </Label>
                    <Select value={formData.useCase} onValueChange={(value) => setFormData({ ...formData, useCase: value })} disabled={loading}>
                      <SelectTrigger className={errors.useCase ? 'border-destructive' : ''}>
                        <SelectValue placeholder="Select use case" />
                      </SelectTrigger>
                      <SelectContent>
                        {USE_CASES.map((useCase) => (
                          <SelectItem key={useCase} value={useCase}>{useCase}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    {errors.useCase && <p className="text-xs text-destructive">{errors.useCase}</p>}
                  </div>
                </div>
              </div>

              {/* Plan Selection */}
              <div className="space-y-4">
                <div className="flex items-center gap-2 pb-2 border-b">
                  <Target className="h-4 w-4 text-primary" />
                  <h4 className="font-semibold text-sm">Plan Interest</h4>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="interestedPlan" className="text-sm font-medium">
                      Interested Plan <span className="text-destructive">*</span>
                    </Label>
                    <Select value={formData.interestedPlan} onValueChange={(value) => setFormData({ ...formData, interestedPlan: value })} disabled={loading}>
                      <SelectTrigger className={errors.interestedPlan ? 'border-destructive' : ''}>
                        <SelectValue placeholder="Select plan" />
                      </SelectTrigger>
                      <SelectContent>
                        {PLANS.map((plan) => (
                          <SelectItem key={plan} value={plan}>{plan}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    {errors.interestedPlan && <p className="text-xs text-destructive">{errors.interestedPlan}</p>}
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="monthlyBudget" className="text-sm font-medium">
                      Monthly Budget (USD)
                    </Label>
                    <Input
                      id="monthlyBudget"
                      type="number"
                      placeholder="e.g., 100"
                      value={formData.monthlyBudget}
                      onChange={(e) => setFormData({ ...formData, monthlyBudget: e.target.value })}
                      disabled={loading}
                    />
                  </div>
                </div>
              </div>

              {/* Additional Message */}
              <div className="space-y-2">
                <Label htmlFor="message" className="text-sm font-medium">
                  Additional Information <span className="text-muted-foreground text-xs">(Optional)</span>
                </Label>
                <Textarea
                  id="message"
                  placeholder="Tell us more about your requirements, preferred payment methods, or any questions..."
                  value={formData.message}
                  onChange={(e) => setFormData({ ...formData, message: e.target.value })}
                  rows={4}
                  disabled={loading}
                  data-testid="inquiry-message-input"
                />
                <p className="text-xs text-muted-foreground">
                  Share any specific requirements or questions you have
                </p>
              </div>

              {/* Submit Button */}
              <div className="pt-4">
                <Button
                  type="submit"
                  className="w-full btn-press text-base py-6"
                  disabled={loading}
                  data-testid="inquiry-submit-button"
                >
                  {loading ? (
                    <>
                      <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                      Submitting your inquiry...
                    </>
                  ) : (
                    <>
                      <Mail className="mr-2 h-5 w-5" />
                      Submit Inquiry
                    </>
                  )}
                </Button>
                <p className="text-xs text-center text-muted-foreground mt-3">
                  🔒 Your information is secure and will only be used to contact you about payment options
                </p>
              </div>
            </motion.form>
          )}
        </AnimatePresence>
      </DialogContent>
    </Dialog>
  );
}
