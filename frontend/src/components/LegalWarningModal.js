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
      <DialogContent 
        className="sm:max-w-2xl max-w-[95vw] max-h-[90vh] overflow-y-auto border-2 border-warning/50 shadow-premium-lg p-4 sm:p-6" 
        hideCloseButton
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.95 }}
          className="py-2 sm:py-6"
        >
          {/* Warning Header */}
          <div className="flex flex-col items-center mb-4 sm:mb-6">
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ type: 'spring', duration: 0.5, delay: 0.1 }}
              className="relative mb-3 sm:mb-4"
            >
              <div className="absolute inset-0 bg-warning/20 rounded-full blur-xl" />
              <div className="relative p-2 sm:p-4 rounded-full bg-warning/10 border-2 border-warning/30">
                <AlertTriangle className="h-8 w-8 sm:h-12 sm:w-12 text-warning" />
              </div>
            </motion.div>
            
            <h2 className="text-lg sm:text-2xl font-display font-bold text-center mb-1 sm:mb-2">
              ⚠️ Terms of Use & Legal Warning
            </h2>
            <p className="text-xs sm:text-sm text-muted-foreground text-center">
              Please read carefully before using Nive AI
            </p>
          </div>

          {/* Warning Content - Scrollable on mobile */}
          <div className="space-y-3 sm:space-y-4 bg-secondary/40 rounded-xl p-3 sm:p-6 border border-warning/20">
            <div className="flex items-start gap-2 sm:gap-3">
              <Shield className="h-4 w-4 sm:h-5 sm:w-5 text-warning flex-shrink-0 mt-0.5" />
              <div className="space-y-1 sm:space-y-2">
                <h3 className="font-semibold text-sm sm:text-base">Prohibited Activities</h3>
                <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed">
                  You are <span className="text-warning font-semibold">strictly prohibited</span> from using Nive AI for:
                </p>
                <ul className="text-xs sm:text-sm text-muted-foreground space-y-0.5 sm:space-y-1 ml-3 sm:ml-4">
                  <li>• Illegal activities or criminal purposes</li>
                  <li>• Harassment, abuse, or harmful content</li>
                  <li>• Creating malware or malicious code</li>
                  <li>• Generating misleading content</li>
                  <li>• Violating intellectual property</li>
                  <li>• Any activity violating laws</li>
                </ul>
              </div>
            </div>

            <div className="flex items-start gap-2 sm:gap-3 pt-3 sm:pt-4 border-t border-border">
              <AlertTriangle className="h-4 w-4 sm:h-5 sm:w-5 text-destructive flex-shrink-0 mt-0.5" />
              <div className="space-y-1 sm:space-y-2">
                <h3 className="font-semibold text-sm sm:text-base text-destructive">Legal Consequences</h3>
                <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed">
                  Violation is a <span className="text-destructive font-semibold">punishable offence</span>. We will:
                </p>
                <ul className="text-xs sm:text-sm text-muted-foreground space-y-0.5 sm:space-y-1 ml-3 sm:ml-4">
                  <li>• Suspend or terminate your account</li>
                  <li>• Report to law enforcement</li>
                  <li>• Cooperate with authorities</li>
                  <li>• Pursue legal action for damages</li>
                </ul>
              </div>
            </div>

            <div className="flex items-start gap-2 sm:gap-3 pt-3 sm:pt-4 border-t border-border">
              <Shield className="h-4 w-4 sm:h-5 sm:w-5 text-success flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-semibold text-sm sm:text-base text-success mb-1">Responsible Use</h3>
                <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed">
                  Use Nive AI ethically for: software development, content creation, marketing, education, and research.
                </p>
              </div>
            </div>
          </div>

          {/* Acknowledgment */}
          <div className="mt-4 sm:mt-6 p-3 sm:p-4 rounded-lg bg-primary/5 border border-primary/20">
            <p className="text-xs sm:text-sm text-center leading-relaxed">
              By continuing, you acknowledge that you have read, understood, and agree to comply with these terms.
            </p>
          </div>

          {/* Action Buttons */}
          <div className="mt-4 sm:mt-6 flex flex-col sm:flex-row items-center justify-between gap-3 sm:gap-4">
            <div className="flex items-center gap-2 text-xs sm:text-sm text-muted-foreground order-2 sm:order-1">
              <div className="w-7 h-7 sm:w-8 sm:h-8 rounded-full bg-primary/10 flex items-center justify-center font-semibold text-primary text-sm sm:text-base">
                {countdown}
              </div>
              <span className="hidden sm:inline">Auto-closing in {countdown} seconds</span>
              <span className="sm:hidden">Closes in {countdown}s</span>
            </div>
            
            <Button
              onClick={onClose}
              className="btn-press w-full sm:w-auto order-1 sm:order-2"
              data-testid="accept-terms-button"
            >
              I Understand & Agree
            </Button>
          </div>

          {/* Close button (X) */}
          <button
            onClick={onClose}
            className="absolute top-2 right-2 sm:top-4 sm:right-4 p-1 rounded-lg hover:bg-secondary transition-colors"
            aria-label="Close"
          >
            <X className="h-4 w-4" />
          </button>
        </motion.div>
      </DialogContent>
    </Dialog>
  );
}

