import { motion } from 'framer-motion';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Switch } from '../ui/switch';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '../ui/dropdown-menu';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '../ui/tooltip';
import { Moon, Sun, LogOut, User, CreditCard, Zap, Crown } from 'lucide-react';

export default function ChatHeader({
  models,
  selectedModel,
  onModelChange,
  theme,
  onThemeToggle,
  user,
  userCredits = 50,
  onLogout,
  onNavigateToPricing,
  mobileMenuButton
}) {
  return (
    <motion.header 
      className="h-16 border-b border-border/50 flex items-center justify-between px-4 bg-background/80 backdrop-blur-xl"
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
    >
      <div className="flex items-center gap-3">
        {mobileMenuButton}
        
        <Select value={selectedModel} onValueChange={onModelChange}>
          <SelectTrigger 
            className="w-[180px] md:w-[220px] glass border-border/50" 
            data-testid="model-select"
          >
            <SelectValue placeholder="Select model" />
          </SelectTrigger>
          <SelectContent className="glass-strong">
            {models.map((model) => (
              <SelectItem 
                key={model.key} 
                value={model.key}
                data-testid={`model-option-${model.key}`}
                className="model-option"
              >
                <div className="flex flex-col">
                  <div className="flex items-center gap-2">
                    <span className="font-medium">{model.name}</span>
                    {model.key === 'ultra' && <Crown className="h-3 w-3 text-yellow-500" />}
                  </div>
                  <span className="text-xs text-muted-foreground">{model.description}</span>
                </div>
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="flex items-center gap-3">
        {/* Credits Badge */}
        <TooltipProvider>
          <Tooltip>
            <TooltipTrigger asChild>
              <motion.button
                onClick={onNavigateToPricing}
                className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-full bg-primary/10 border border-primary/20 hover:bg-primary/20 transition-colors"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <Zap className="h-4 w-4 text-primary" />
                <span className="text-sm font-medium">{userCredits === -1 ? '∞' : userCredits}</span>
              </motion.button>
            </TooltipTrigger>
            <TooltipContent>
              <p>Your credits • Click to upgrade</p>
            </TooltipContent>
          </Tooltip>
        </TooltipProvider>

        {/* Theme Toggle */}
        <TooltipProvider>
          <Tooltip>
            <TooltipTrigger asChild>
              <div className="flex items-center gap-2 p-1 rounded-full bg-secondary/50">
                <Sun className="h-4 w-4 text-muted-foreground" />
                <Switch
                  checked={theme === 'dark'}
                  onCheckedChange={onThemeToggle}
                  data-testid="theme-toggle-switch"
                />
                <Moon className="h-4 w-4 text-muted-foreground" />
              </div>
            </TooltipTrigger>
            <TooltipContent>
              {theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}
            </TooltipContent>
          </Tooltip>
        </TooltipProvider>

        {/* User Menu */}
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" size="icon" className="hidden md:flex">
              <motion.div 
                className="h-9 w-9 rounded-full bg-gradient-to-br from-primary/30 to-primary/10 flex items-center justify-center border border-primary/20"
                whileHover={{ scale: 1.1 }}
              >
                <span className="text-sm font-semibold text-primary">
                  {user?.name?.charAt(0)?.toUpperCase() || user?.email?.charAt(0)?.toUpperCase() || 'U'}
                </span>
              </motion.div>
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="glass-strong">
            <DropdownMenuItem className="text-muted-foreground" disabled>
              <User className="h-4 w-4 mr-2" />
              {user?.email}
            </DropdownMenuItem>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={onNavigateToPricing}>
              <CreditCard className="h-4 w-4 mr-2" />
              Upgrade Plan
            </DropdownMenuItem>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={onLogout} className="text-destructive focus:text-destructive">
              <LogOut className="h-4 w-4 mr-2" />
              Sign out
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </motion.header>
  );
}
