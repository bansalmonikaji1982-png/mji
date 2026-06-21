import { useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ScrollArea } from '../ui/scroll-area';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Badge } from '../ui/badge';
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '../ui/dropdown-menu';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '../ui/dialog';
import { Skeleton } from '../ui/skeleton';
import { Sparkles, Plus, MoreHorizontal, Trash2, Pencil, LogOut, CreditCard, Zap } from 'lucide-react';

export default function Sidebar({
  conversations,
  activeConversation,
  onSelectConversation,
  onNewChat,
  onDeleteConversation,
  onRenameConversation,
  user,
  userCredits = 50,
  onLogout,
  onNavigateToPricing,
  loading
}) {
  const [renameDialogOpen, setRenameDialogOpen] = useState(false);
  const [renameConversationId, setRenameConversationId] = useState(null);
  const [renameTitle, setRenameTitle] = useState('');
  const inputRef = useRef(null);

  const handleRename = (conv) => {
    setRenameConversationId(conv.id);
    setRenameTitle(conv.title);
    setRenameDialogOpen(true);
  };

  const submitRename = () => {
    if (renameTitle.trim() && renameConversationId) {
      onRenameConversation(renameConversationId, renameTitle.trim());
      setRenameDialogOpen(false);
    }
  };

  return (
    <div className="sidebar h-full flex flex-col glass-strong">
      {/* Header */}
      <div className="p-4 border-b border-border/50">
        <motion.div 
          className="flex items-center gap-2 mb-4"
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
        >
          <div className="p-2 rounded-xl bg-primary/10 animate-pulse-glow">
            <Sparkles className="h-5 w-5 text-primary" />
          </div>
          <h1 className="text-xl font-bold font-display">Nive AI</h1>
        </motion.div>
        
        <Button
          onClick={onNewChat}
          className="w-full justify-start gap-2 hover-lift"
          variant="outline"
          data-testid="sidebar-new-chat-button"
        >
          <Plus className="h-4 w-4" />
          New chat
        </Button>
      </div>

      {/* Credits Display */}
      <div className="px-4 py-3 border-b border-border/50">
        <motion.div 
          className="flex items-center justify-between p-3 rounded-xl bg-gradient-to-r from-primary/10 to-transparent border border-primary/20"
          whileHover={{ scale: 1.02 }}
          transition={{ type: "spring", stiffness: 400 }}
        >
          <div className="flex items-center gap-2">
            <Zap className="h-4 w-4 text-primary" />
            <span className="text-sm font-medium">Credits</span>
          </div>
          <Badge variant="secondary" className="font-bold">
            {userCredits === -1 ? '∞' : userCredits}
          </Badge>
        </motion.div>
        <Button
          variant="ghost"
          size="sm"
          className="w-full mt-2 text-xs text-muted-foreground hover:text-primary"
          onClick={onNavigateToPricing}
        >
          <CreditCard className="h-3 w-3 mr-1" />
          Get more credits
        </Button>
      </div>

      {/* Conversations List */}
      <ScrollArea className="flex-1 px-2 py-2">
        {loading ? (
          <div className="space-y-2 p-2">
            {[1, 2, 3].map(i => (
              <Skeleton key={i} className="h-10 w-full" />
            ))}
          </div>
        ) : conversations.length === 0 ? (
          <motion.div 
            className="text-center text-muted-foreground text-sm p-6"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
          >
            <div className="p-4 rounded-2xl bg-secondary/50 mb-3">
              <Sparkles className="h-8 w-8 mx-auto text-primary/50 mb-2" />
              <p>No conversations yet</p>
            </div>
            <p className="text-xs">Start a new chat to begin!</p>
          </motion.div>
        ) : (
          <AnimatePresence>
            <div className="space-y-1">
              {conversations.map((conv, index) => (
                <motion.div
                  key={conv.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: -20 }}
                  transition={{ delay: index * 0.05 }}
                  className={`group sidebar-item cursor-pointer ${
                    activeConversation?.id === conv.id ? 'active' : ''
                  }`}
                  onClick={() => onSelectConversation(conv)}
                  data-testid={`conversation-item-${conv.id}`}
                >
                  <span className="truncate flex-1 text-sm">{conv.title}</span>
                  
                  <DropdownMenu>
                    <DropdownMenuTrigger asChild>
                      <Button
                        variant="ghost"
                        size="icon"
                        className="h-6 w-6 opacity-0 group-hover:opacity-100 transition-opacity"
                        onClick={(e) => e.stopPropagation()}
                        data-testid={`conversation-menu-${conv.id}`}
                      >
                        <MoreHorizontal className="h-4 w-4" />
                      </Button>
                    </DropdownMenuTrigger>
                    <DropdownMenuContent align="end" className="glass">
                      <DropdownMenuItem onClick={(e) => {
                        e.stopPropagation();
                        handleRename(conv);
                      }}>
                        <Pencil className="h-4 w-4 mr-2" />
                        Rename
                      </DropdownMenuItem>
                      <DropdownMenuSeparator />
                      <DropdownMenuItem
                        className="text-destructive focus:text-destructive"
                        onClick={(e) => {
                          e.stopPropagation();
                          onDeleteConversation(conv.id);
                        }}
                      >
                        <Trash2 className="h-4 w-4 mr-2" />
                        Delete
                      </DropdownMenuItem>
                    </DropdownMenuContent>
                  </DropdownMenu>
                </motion.div>
              ))}
            </div>
          </AnimatePresence>
        )}
      </ScrollArea>

      {/* User Section */}
      <div className="p-4 border-t border-border/50">
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" className="w-full justify-start gap-3 hover-lift">
              <div className="h-9 w-9 rounded-full bg-gradient-to-br from-primary/30 to-primary/10 flex items-center justify-center border border-primary/20">
                <span className="text-sm font-semibold text-primary">
                  {user?.name?.charAt(0)?.toUpperCase() || user?.email?.charAt(0)?.toUpperCase() || 'U'}
                </span>
              </div>
              <div className="flex flex-col items-start">
                <span className="truncate text-sm font-medium">{user?.name || 'User'}</span>
                <span className="text-xs text-muted-foreground truncate">{user?.email}</span>
              </div>
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-56 glass">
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

      {/* Rename Dialog */}
      <Dialog open={renameDialogOpen} onOpenChange={setRenameDialogOpen}>
        <DialogContent className="glass-strong">
          <DialogHeader>
            <DialogTitle>Rename conversation</DialogTitle>
          </DialogHeader>
          <Input
            ref={inputRef}
            value={renameTitle}
            onChange={(e) => setRenameTitle(e.target.value)}
            placeholder="Enter new title"
            onKeyDown={(e) => e.key === 'Enter' && submitRename()}
            className="mt-2"
          />
          <DialogFooter className="mt-4">
            <Button variant="outline" onClick={() => setRenameDialogOpen(false)}>
              Cancel
            </Button>
            <Button onClick={submitRename}>Save</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
