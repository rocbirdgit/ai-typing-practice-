import { onMounted, onUnmounted, nextTick } from 'vue';

interface KeyboardHandlers {
  onCtrlR?: () => void;
  onCtrlN?: () => void;
  onEscape?: () => void;
  onTab?: (e: KeyboardEvent) => void;
  onEnter?: (e: KeyboardEvent) => void;
}

export function useKeyboard(handlers: KeyboardHandlers) {
  const handleKeyDown = (e: KeyboardEvent) => {
    const isCtrl = e.ctrlKey || e.metaKey;

    if (isCtrl && e.key === 'r') {
      e.preventDefault();
      handlers.onCtrlR?.();
      return;
    }

    if (isCtrl && e.key === 'n') {
      e.preventDefault();
      handlers.onCtrlN?.();
      return;
    }

    if (e.key === 'Escape') {
      handlers.onEscape?.();
      return;
    }

    if (e.key === 'Tab') {
      handlers.onTab?.(e);
      return;
    }

    if (e.key === 'Enter') {
      handlers.onEnter?.(e);
      return;
    }
  };

  onMounted(() => {
    window.addEventListener('keydown', handleKeyDown);
  });

  onUnmounted(() => {
    window.removeEventListener('keydown', handleKeyDown);
  });
}

export function useInputKeyboard(inputEl: HTMLTextAreaElement | null, options: {
  sourceLength: number;
  userInputLength: number;
  onComplete?: () => void;
}) {
  const handleKeyDown = (e: KeyboardEvent) => {
    if (!inputEl) return;

    if (e.key === 'Tab') {
      e.preventDefault();
      return;
    }

    const cursorPos = inputEl.selectionStart;

    if (cursorPos < options.userInputLength && e.key !== 'Backspace' && e.key !== 'Delete') {
      const isArrowKey = ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(e.key);
      if (!isArrowKey) {
        nextTick(() => {
          inputEl.setSelectionRange(options.userInputLength, options.userInputLength);
        });
      }
    }

    if (e.key === 'Enter') {
      if (options.userInputLength >= options.sourceLength) {
        e.preventDefault();
        options.onComplete?.();
      }
    }
  };

  return { handleKeyDown };
}