import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { motion } from 'framer-motion';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { toast } from 'sonner';
import axios from 'axios';
import {
  Sparkles,
  Check,
  Zap,
  Crown,
  Rocket,
  ArrowLeft,
  CreditCard,
  Gift,
  Shield,
  Clock,
  Users
} from 'lucide-react';
import PoweredBy from '../components/PoweredBy';
import InternationalInquiryForm from '../components/InternationalInquiryForm';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function PricingPage() {
  const { user, token } = useAuth();
  const navigate = useNavigate();
  const [plans, setPlans] = useState([]);
  const [creditPacks, setCreditPacks] = useState([]);
  const [currentPlan, setCurrentPlan] = useState('free');
  const [userCredits, setUserCredits] = useState(0);
  const [loading, setLoading] = useState(false);
  const [selectedTab, setSelectedTab] = useState('plans');

  useEffect(() => {
    fetchPricing();
    if (token) {
      fetchUserSubscription();
    }
  }, [token]);

  const fetchPricing = async () => {
    try {
      const response = await axios.get(`${API}/pricing/plans`);
      setPlans(response.data.plans);
      setCreditPacks(response.data.credit_packs);
    } catch (error) {
      console.error('Failed to fetch pricing:', error);
    }
  };

  const fetchUserSubscription = async () => {
    try {
      const response = await axios.get(`${API}/user/subscription`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setCurrentPlan(response.data.plan);
      setUserCredits(response.data.credits);
    } catch (error) {
      console.error('Failed to fetch subscription:', error);
    }
  };

  const loadRazorpay = () => {
    return new Promise((resolve) => {
      const script = document.createElement('script');
      script.src = 'https://checkout.razorpay.com/v1/checkout.js';
      script.onload = () => resolve(true);
      script.onerror = () => resolve(false);
      document.body.appendChild(script);
    });
  };

  const handlePayment = async (planType, planId) => {
    if (!token) {
      toast.error('Please login to subscribe');
      navigate('/login');
      return;
    }

    // Check for free plan
    const plan = plans.find(p => p.id === planId);
    if (plan && plan.price === 0) {
      try {
        await axios.post(`${API}/payment/activate-free`, {}, {
          headers: { Authorization: `Bearer ${token}` }
        });
        toast.success('Free plan activated!');
        fetchUserSubscription();
        return;
      } catch (error) {
        toast.error('Failed to activate free plan');
        return;
      }
    }

    setLoading(true);

    try {
      const res = await loadRazorpay();
      if (!res) {
        toast.error('Failed to load payment gateway');
        setLoading(false);
        return;
      }

      const orderResponse = await axios.post(
        `${API}/payment/create-order`,
        { plan_type: planType, plan_id: planId },
        { headers: { Authorization: `Bearer ${token}` } }
      );

      const { order_id, amount, currency, key_id, description, prefill } = orderResponse.data;

      const options = {
        key: key_id,
        amount: amount,
        currency: currency,
        name: 'Nive AI',
        description: description,
        order_id: order_id,
        handler: async (response) => {
          try {
            const verifyResponse = await axios.post(
              `${API}/payment/verify`,
              {
                razorpay_order_id: response.razorpay_order_id,
                razorpay_payment_id: response.razorpay_payment_id,
                razorpay_signature: response.razorpay_signature
              },
              { headers: { Authorization: `Bearer ${token}` } }
            );

            if (verifyResponse.data.success) {
              toast.success(
                verifyResponse.data.type === 'subscription'
                  ? `${verifyResponse.data.plan} plan activated!`
                  : `${verifyResponse.data.credits_added} credits added!`
              );
              fetchUserSubscription();
            }
          } catch (error) {
            toast.error('Payment verification failed');
          }
        },
        prefill: prefill,
        theme: {
          color: '#2DD4BF'
        },
        modal: {
          ondismiss: () => {
            setLoading(false);
          }
        }
      };

      const paymentObject = new window.Razorpay(options);
      paymentObject.open();
    } catch (error) {
      console.error('Payment error:', error);
      toast.error('Failed to initiate payment');
    } finally {
      setLoading(false);
    }
  };

  const planIcons = {
    free: <Gift className="h-6 w-6" />,
    starter: <Zap className="h-6 w-6" />,
    pro: <Crown className="h-6 w-6" />,
    unlimited: <Rocket className="h-6 w-6" />
  };

  return (
    <div className="min-h-screen bg-background relative overflow-hidden">
      {/* Background */}
      <div className="bg-pattern" />
      <div className="gradient-hero absolute inset-0" />

      {/* Content */}
      <div className="relative z-10">
        {/* Header */}
        <header className="border-b border-border/50 bg-background/80 backdrop-blur-xl sticky top-0 z-50">
          <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Button
                variant="ghost"
                size="icon"
                onClick={() => navigate('/')}
              >
                <ArrowLeft className="h-5 w-5" />
              </Button>
              <div className="flex items-center gap-2">
                <Sparkles className="h-6 w-6 text-primary" />
                <span className="text-xl font-bold font-display">Nive AI</span>
              </div>
            </div>

            {token && (
              <div className="flex items-center gap-4">
                <div className="stat-card py-2 px-4">
                  <span className="text-sm text-muted-foreground">Credits: </span>
                  <span className="font-bold text-primary">{userCredits === -1 ? '∞' : userCredits}</span>
                </div>
                <Badge variant="secondary" className="capitalize">
                  {currentPlan} Plan
                </Badge>
              </div>
            )}
          </div>
        </header>

        {/* Hero */}
        <section className="py-16 px-4">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="max-w-3xl mx-auto text-center"
          >
            <h1 className="text-4xl md:text-5xl font-bold font-display mb-4">
              Choose Your Plan
            </h1>
            <p className="text-lg text-muted-foreground mb-8">
              Unlock the full power of AI with our flexible pricing plans
            </p>

            {/* Tab Switcher */}
            <div className="inline-flex items-center gap-2 p-1 bg-secondary rounded-lg mb-12">
              <button
                onClick={() => setSelectedTab('plans')}
                className={`px-6 py-2 rounded-md transition-all ${
                  selectedTab === 'plans'
                    ? 'bg-primary text-primary-foreground'
                    : 'text-muted-foreground hover:text-foreground'
                }`}
              >
                Subscription Plans
              </button>
              <button
                onClick={() => setSelectedTab('credits')}
                className={`px-6 py-2 rounded-md transition-all ${
                  selectedTab === 'credits'
                    ? 'bg-primary text-primary-foreground'
                    : 'text-muted-foreground hover:text-foreground'
                }`}
              >
                Credit Packs
              </button>
            </div>
          </motion.div>
        </section>

        {/* Pricing Grid */}
        <section className="pb-24 px-4">
          {selectedTab === 'plans' ? (
            <div className="max-w-6xl mx-auto grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              {plans.map((plan, index) => (
                <motion.div
                  key={plan.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className={`pricing-card ${plan.id === 'pro' ? 'featured' : ''}`}
                >
                  {plan.id === 'pro' && (
                    <Badge className="absolute top-4 right-4 bg-primary text-primary-foreground">
                      Popular
                    </Badge>
                  )}

                  <div className="flex items-center gap-3 mb-4">
                    <div className="p-2 rounded-lg bg-primary/10 text-primary">
                      {planIcons[plan.id]}
                    </div>
                    <h3 className="text-xl font-bold">{plan.name}</h3>
                  </div>

                  <div className="mb-6">
                    <span className="text-4xl font-bold">{plan.price_display}</span>
                    {plan.price > 0 && (
                      <span className="text-muted-foreground">/month</span>
                    )}
                  </div>

                  <ul className="space-y-3 mb-8">
                    {plan.features.map((feature, i) => (
                      <li key={i} className="flex items-center gap-2 text-sm">
                        <Check className="h-4 w-4 text-primary flex-shrink-0" />
                        <span>{feature}</span>
                      </li>
                    ))}
                  </ul>

                  <Button
                    className={`w-full ${
                      plan.id === 'pro'
                        ? 'bg-primary hover:bg-primary/90'
                        : ''
                    }`}
                    variant={plan.id === 'pro' ? 'default' : 'outline'}
                    disabled={loading || currentPlan === plan.id}
                    onClick={() => handlePayment('subscription', plan.id)}
                  >
                    {currentPlan === plan.id ? 'Current Plan' : 
                     plan.price === 0 ? 'Get Started Free' : 'Subscribe'}
                  </Button>
                </motion.div>
              ))}
            </div>
          ) : (
            <div className="max-w-4xl mx-auto grid md:grid-cols-3 gap-6">
              {creditPacks.map((pack, index) => (
                <motion.div
                  key={pack.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className="credit-card hover-lift"
                >
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center gap-2">
                      <CreditCard className="h-5 w-5 text-primary" />
                      <h3 className="font-bold">{pack.name}</h3>
                    </div>
                    {pack.bonus && (
                      <Badge variant="secondary" className="text-xs">
                        {pack.bonus}
                      </Badge>
                    )}
                  </div>

                  <div className="mb-4">
                    <span className="text-3xl font-bold">{pack.price_display}</span>
                  </div>

                  <p className="text-sm text-muted-foreground mb-6">
                    {pack.credits} messages to use anytime
                  </p>

                  <Button
                    className="w-full"
                    variant="outline"
                    disabled={loading}
                    onClick={() => handlePayment('credits', pack.id)}
                  >
                    Buy Credits
                  </Button>
                </motion.div>
              ))}
            </div>
          )}
        </section>

        {/* FAQ or Info */}
        <section className="py-16 px-4 border-t border-border/50 bg-gradient-to-b from-background to-secondary/20">
          <div className="max-w-3xl mx-auto">
            {/* International Inquiry */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              className="mb-12"
            >
              <div className="text-center mb-6">
                <h2 className="text-2xl font-bold mb-2">🌍 International Customers</h2>
                <p className="text-muted-foreground">
                  We currently accept payments in INR (₹) only. If you're outside India, we'd love to help!
                </p>
              </div>
              <div className="max-w-md mx-auto">
                <InternationalInquiryForm />
              </div>
            </motion.div>

            {/* Trust Badges */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: 0.1 }}
                className="text-center p-6 rounded-xl bg-secondary/40 border border-border"
              >
                <Shield className="h-8 w-8 mx-auto mb-3 text-primary" />
                <h3 className="font-semibold mb-1">Secure Payments</h3>
                <p className="text-sm text-muted-foreground">Bank-grade encryption with Razorpay</p>
              </motion.div>
              
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: 0.2 }}
                className="text-center p-6 rounded-xl bg-secondary/40 border border-border"
              >
                <Clock className="h-8 w-8 mx-auto mb-3 text-primary" />
                <h3 className="font-semibold mb-1">24/7 Support</h3>
                <p className="text-sm text-muted-foreground">We're here whenever you need help</p>
              </motion.div>
              
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: 0.3 }}
                className="text-center p-6 rounded-xl bg-secondary/40 border border-border"
              >
                <Users className="h-8 w-8 mx-auto mb-3 text-primary" />
                <h3 className="font-semibold mb-1">Growing Community</h3>
                <p className="text-sm text-muted-foreground">Join thousands of satisfied users</p>
              </motion.div>
            </div>

            {/* Contact Section */}
            <div className="text-center">
              <h2 className="text-2xl font-bold mb-4">Still have questions?</h2>
              <p className="text-muted-foreground mb-6">
                Need help choosing the right plan? Our team is here to assist you.
              </p>
              <div className="flex items-center justify-center gap-4 mb-8">
                <Button variant="outline" onClick={() => navigate('/')}>
                  <ArrowLeft className="mr-2 h-4 w-4" />
                  Back to Chat
                </Button>
                <Button variant="outline" asChild>
                  <a href="mailto:ankitbansalmicrosoftazure@gmail.com?subject=Nive AI Support Request&body=Hi, I need help with...">
                    Contact Support
                  </a>
                </Button>
              </div>
              
              {/* Powered By Badge */}
              <PoweredBy className="mt-4" />
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}
