import { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { AlertTriangle, X, Shield } from 'lucide-react';
import { Button } from './ui/button';
import { Dialog, DialogContent } from './ui/dialog';

export default function LegalWarningModal({ open, onClose }) {
  const [countdown, setCountdown] = useState(10);

  useEffect(() => {
    if (!open) return;

    // Countdown timer
    const timer = setInterval(() => {
      setCountdown((prev) => {
        if (prev <= 1) {
          clearInterval(timer);
          onClose();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(timer);
  }, [open, onClose]);

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent className="sm:max-w-2xl border-2 border-warning/50 shadow-premium-lg" hideCloseButton>
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.95 }}
          className="py-6"
        >
          {/* Warning Header */}
          <div className="flex flex-col items-center mb-6">
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ type: 'spring', duration: 0.5, delay: 0.1 }}
              className="relative mb-4"
            >
              <div className="absolute inset-0 bg-warning/20 rounded-full blur-xl" />
              <div className="relative p-4 rounded-full bg-warning/10 border-2 border-warning/30">
                <AlertTriangle className="h-12 w-12 text-warning" />
              </div>
            </motion.div>
            
            <h2 className="text-2xl font-display font-bold text-center mb-2">
              ⚠️ Terms of Use & Legal Warning
            </h2>
            <p className="text-sm text-muted-foreground text-center">
              Please read carefully before using Nive AI
            </p>
          </div>

          {/* Warning Content */}
          <div className="space-y-4 bg-secondary/40 rounded-xl p-6 border border-warning/20">
            <div className="flex items-start gap-3">
              <Shield className="h-5 w-5 text-warning flex-shrink-0 mt-0.5" />
              <div className="space-y-2">
                <h3 className="font-semibold text-base">Prohibited Activities</h3>
                <p className="text-sm text-muted-foreground leading-relaxed">
                  You are <span className="text-warning font-semibold">strictly prohibited</span> from using Nive AI for:
                </p>
                <ul className="text-sm text-muted-foreground space-y-1 ml-4">
                  <li>• Illegal activities or criminal purposes</li>
                  <li>• Harassment, abuse, or harmful content</li>
                  <li>• Creating malware, viruses, or malicious code</li>
                  <li>• Generating misleading or fraudulent content</li>
                  <li>• Violating intellectual property rights</li>
                  <li>• Any activity that violates laws in your jurisdiction</li>
                </ul>
              </div>
            </div>

            <div className="flex items-start gap-3 pt-4 border-t border-border">
              <AlertTriangle className="h-5 w-5 text-destructive flex-shrink-0 mt-0.5" />
              <div className="space-y-2">
                <h3 className="font-semibold text-base text-destructive">Legal Consequences</h3>
                <p className="text-sm text-muted-foreground leading-relaxed">
                  Violation of these terms is a <span className="text-destructive font-semibold">punishable offence</span>. We monitor usage and will:
                </p>
                <ul className="text-sm text-muted-foreground space-y-1 ml-4">
                  <li>• Immediately suspend or terminate your account</li>
                  <li>• Report illegal activities to law enforcement</li>
                  <li>• Cooperate fully with legal authorities</li>
                  <li>• Pursue legal action for damages</li>
                </ul>
              </div>
            </div>

            <div className="flex items-start gap-3 pt-4 border-t border-border">
              <Shield className="h-5 w-5 text-success flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-semibold text-base text-success mb-1">Responsible Use</h3>
                <p className="text-sm text-muted-foreground leading-relaxed">
                  Use Nive AI ethically for legitimate purposes: software development, content creation, 
                  marketing, education, and research. We're here to empower positive innovation.
                </p>
              </div>
            </div>
          </div>

          {/* Acknowledgment */}
          <div className="mt-6 p-4 rounded-lg bg-primary/5 border border-primary/20">
            <p className="text-sm text-center">
              By continuing to use Nive AI, you acknowledge that you have read, understood, 
              and agree to comply with these terms and accept full responsibility for your actions.
            </p>
          </div>

          {/* Action Buttons */}
          <div className="mt-6 flex items-center justify-between gap-4">
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center font-semibold text-primary">
                {countdown}
              </div>
              <span>Auto-closing in {countdown} seconds</span>
            </div>
            
            <Button
              onClick={onClose}
              className="btn-press"
              data-testid="accept-terms-button"
            >
              I Understand & Agree
            </Button>
          </div>

          {/* Close button (X) */}
          <button
            onClick={onClose}
            className="absolute top-4 right-4 p-1 rounded-lg hover:bg-secondary transition-colors"
            aria-label="Close"
          >
            <X className="h-4 w-4" />
          </button>
        </motion.div>
      </DialogContent>
    </Dialog>
  );
}
