<template>
  <div class="keyboard-container">
    <div class="keyboard-base">
      <div
        v-for="(key, index) in keyboardLayout"
        :key="index"
        :class="getKeyClasses(key)"
        @click="handleKeyClick(key)"
      >
        {{ key.label }}
      </div>
    </div>
    
    <div v-if="showInputArea" class="input-area">
      <textarea
        v-model="inputValue"
        class="input-textarea"
        placeholder="点击键盘或使用物理键盘输入..."
        :disabled="disabled"
      ></textarea>
    </div>

    <div v-if="showStats" class="keyboard-stats">
      <div class="stat-item">
        <span class="stat-label">已输入</span>
        <span class="stat-value">{{ inputValue.length }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">按键次数</span>
        <span class="stat-value">{{ keyPressCount }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">特殊按键</span>
        <span class="stat-value">{{ specialKeyCount }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
/**
 * VirtualKeyboard.vue - 虚拟键盘组件
 * 
 * @description 
 * 提供完整的虚拟键盘功能，支持键盘点击和物理键盘输入
 * 包含响应式布局、按键高亮、输入统计等功能
 * 
 * @props {Boolean} showInputArea - 是否显示输入区域
 * @props {Boolean} showStats - 是否显示统计信息
 * @props {Boolean} disabled - 是否禁用键盘
 * @props {String} modelValue - 输入值（用于双向绑定）
 * 
 * @events {input} - 输入事件，传递当前输入值
 * @events {keypress} - 按键事件，传递按键信息
 * @events {specialkey} - 特殊按键事件
 */
import { ref, computed, onMounted, onUnmounted, watch } from 'vue';

const props = defineProps({
  showInputArea: {
    type: Boolean,
    default: true
  },
  showStats: {
    type: Boolean,
    default: true
  },
  disabled: {
    type: Boolean,
    default: false
  },
  modelValue: {
    type: String,
    default: ''
  },
  highlightKeys: {
    type: Array,
    default: () => []
  },
  currentTarget: {
    type: String,
    default: ''
  },
  keyStatus: {
    type: Object,
    default: () => ({})
  }
});

const emit = defineEmits(['input', 'keypress', 'specialkey', 'update:modelValue']);

const inputValue = ref(props.modelValue);
const pressedKeys = ref(new Set());
const keyPressCount = ref(0);
const specialKeyCount = ref(0);

const keyMap = {
  'Backquote': '~',
  'Digit1': '1',
  'Digit2': '2',
  'Digit3': '3',
  'Digit4': '4',
  'Digit5': '5',
  'Digit6': '6',
  'Digit7': '7',
  'Digit8': '8',
  'Digit9': '9',
  'Digit0': '0',
  'Minus': '-',
  'Equal': '+',
  'Backspace': 'Delete',
  'Tab': 'Tab',
  'KeyQ': 'Q',
  'KeyW': 'w',
  'KeyE': 'E',
  'KeyR': 'R',
  'KeyT': 'T',
  'KeyY': 'Y',
  'KeyU': 'U',
  'KeyI': 'I',
  'KeyO': 'O',
  'KeyP': 'P',
  'BracketLeft': '[',
  'BracketRight': ']',
  'Backslash': '\\',
  'CapsLock': 'CapsLock',
  'KeyA': 'A',
  'KeyS': 'S',
  'KeyD': 'D',
  'KeyF': 'F',
  'KeyG': 'G',
  'KeyH': 'H',
  'KeyJ': 'J',
  'KeyK': 'K',
  'KeyL': 'L',
  'Semicolon': ';',
  'Quote': "'",
  'Enter': 'Return',
  'ShiftLeft': 'Shift',
  'KeyZ': 'Z',
  'KeyX': 'X',
  'KeyC': 'C',
  'KeyV': 'V',
  'KeyB': 'B',
  'KeyN': 'N',
  'KeyM': 'M',
  'Comma': ',',
  'Period': '.',
  'Slash': '/',
  'ShiftRight': 'Shift',
  'ControlLeft': 'Ctrl',
  'AltLeft': 'Alt',
  'MetaLeft': 'Command',
  'Space': 'Space',
  'MetaRight': 'command',
  'AltRight': 'Alt',
  'ControlRight': 'Ctrl',
  'ContextMenu': 'Fn'
};

const specialKeys = ['Tab', 'Delete', 'CapsLock', 'Return', 'Shift', 'Ctrl', 'Alt', 'Command', 'Space', 'Fn'];

const keyboardLayout = [
  { label: '~', code: 'Backquote', type: 'color' },
  { label: '1', code: 'Digit1', type: 'normal' },
  { label: '2', code: 'Digit2', type: 'normal' },
  { label: '3', code: 'Digit3', type: 'normal' },
  { label: '4', code: 'Digit4', type: 'normal' },
  { label: '5', code: 'Digit5', type: 'normal' },
  { label: '6', code: 'Digit6', type: 'normal' },
  { label: '7', code: 'Digit7', type: 'normal' },
  { label: '8', code: 'Digit8', type: 'normal' },
  { label: '9', code: 'Digit9', type: 'normal' },
  { label: '0', code: 'Digit0', type: 'normal' },
  { label: '-', code: 'Minus', type: 'normal' },
  { label: '+', code: 'Equal', type: 'normal' },
  { label: 'Delete', code: 'Backspace', type: 'color', span: 4 },
  { label: 'Tab', code: 'Tab', type: 'color', span: 3 },
  { label: 'Q', code: 'KeyQ', type: 'normal' },
  { label: 'w', code: 'KeyW', type: 'normal' },
  { label: 'E', code: 'KeyE', type: 'normal' },
  { label: 'R', code: 'KeyR', type: 'normal' },
  { label: 'T', code: 'KeyT', type: 'normal' },
  { label: 'Y', code: 'KeyY', type: 'normal' },
  { label: 'U', code: 'KeyU', type: 'normal' },
  { label: 'I', code: 'KeyI', type: 'normal' },
  { label: 'O', code: 'KeyO', type: 'normal' },
  { label: 'P', code: 'KeyP', type: 'normal' },
  { label: '[', code: 'BracketLeft', type: 'normal' },
  { label: ']', code: 'BracketRight', type: 'normal' },
  { label: '\\', code: 'Backslash', type: 'color', span: 3 },
  { label: 'CapsLock', code: 'CapsLock', type: 'color', span: 4 },
  { label: 'A', code: 'KeyA', type: 'normal' },
  { label: 'S', code: 'KeyS', type: 'normal' },
  { label: 'D', code: 'KeyD', type: 'normal' },
  { label: 'F', code: 'KeyF', type: 'normal' },
  { label: 'G', code: 'KeyG', type: 'normal' },
  { label: 'H', code: 'KeyH', type: 'normal' },
  { label: 'J', code: 'KeyJ', type: 'normal' },
  { label: 'K', code: 'KeyK', type: 'normal' },
  { label: 'L', code: 'KeyL', type: 'normal' },
  { label: ';', code: 'Semicolon', type: 'normal' },
  { label: "'", code: 'Quote', type: 'normal' },
  { label: 'Return', code: 'Enter', type: 'return', span: 4 },
  { label: 'Shift', code: 'ShiftLeft', type: 'color', span: 5 },
  { label: 'Z', code: 'KeyZ', type: 'normal' },
  { label: 'X', code: 'KeyX', type: 'normal' },
  { label: 'C', code: 'KeyC', type: 'normal' },
  { label: 'V', code: 'KeyV', type: 'normal' },
  { label: 'B', code: 'KeyB', type: 'normal' },
  { label: 'N', code: 'KeyN', type: 'normal' },
  { label: 'M', code: 'KeyM', type: 'normal' },
  { label: ',', code: 'Comma', type: 'normal' },
  { label: '.', code: 'Period', type: 'normal' },
  { label: '/', code: 'Slash', type: 'normal' },
  { label: 'Shift', code: 'ShiftRight', type: 'color', span: 5 },
  { label: 'Ctrl', code: 'ControlLeft', type: 'color', span: 3 },
  { label: 'Alt', code: 'AltLeft', type: 'color' },
  { label: 'Command', code: 'MetaLeft', type: 'color', span: 3 },
  { label: 'Space', code: 'Space', type: 'space', span: 13 },
  { label: 'command', code: 'MetaRight', type: 'color', span: 3 },
  { label: 'Alt', code: 'AltRight', type: 'color' },
  { label: 'Ctrl', code: 'ControlRight', type: 'color' },
  { label: 'Fn', code: 'ContextMenu', type: 'color' }
];

const getKeyClasses = (key) => {
  const classes = ['key'];
  
  if (key.type) {
    classes.push(key.type);
  }
  
  if (key.span) {
    classes.push(`span-${key.span}`);
  }
  
  if (pressedKeys.value.has(key.code)) {
    classes.push('active');
  }
  
  if (props.highlightKeys.length > 0 && props.highlightKeys.includes(key.label)) {
    classes.push('highlight');
  }
  
  if (props.currentTarget && key.label === props.currentTarget) {
    classes.push('target');
  }
  
  const status = props.keyStatus[key.label];
  if (status === 'correct') {
    classes.push('correct');
  } else if (status === 'error') {
    classes.push('error');
  }
  
  return classes;
};

const handleKeyClick = (key) => {
  if (props.disabled) return;
  
  keyPressCount.value++;
  
  if (specialKeys.includes(key.label)) {
    specialKeyCount.value++;
    emit('specialkey', { key: key.label, code: key.code });
    
    switch (key.code) {
      case 'Backspace':
        inputValue.value = inputValue.value.slice(0, -1);
        break;
      case 'Tab':
        inputValue.value += '\t';
        break;
      case 'Enter':
        inputValue.value += '\n';
        break;
      case 'Space':
        inputValue.value += ' ';
        break;
    }
  } else {
    inputValue.value += key.label;
  }
  
  emit('input', inputValue.value);
  emit('keypress', { key: key.label, code: key.code });
  
  pressedKeys.value.add(key.code);
  setTimeout(() => {
    pressedKeys.value.delete(key.code);
  }, 150);
};

const handlePhysicalKeyDown = (event) => {
  if (props.disabled) return;
  
  const keyLabel = keyMap[event.code];
  if (!keyLabel) return;
  
  keyPressCount.value++;
  pressedKeys.value.add(event.code);
  
  if (specialKeys.includes(keyLabel)) {
    specialKeyCount.value++;
    emit('specialkey', { key: keyLabel, code: event.code });
  } else {
    inputValue.value += keyLabel;
    emit('keypress', { key: keyLabel, code: event.code });
  }
  
  emit('input', inputValue.value);
};

const handlePhysicalKeyUp = (event) => {
  pressedKeys.value.delete(event.code);
};

watch(() => props.modelValue, (newVal) => {
  inputValue.value = newVal;
});

watch(inputValue, (newVal) => {
  emit('update:modelValue', newVal);
});

onMounted(() => {
  window.addEventListener('keydown', handlePhysicalKeyDown);
  window.addEventListener('keyup', handlePhysicalKeyUp);
});

onUnmounted(() => {
  window.removeEventListener('keydown', handlePhysicalKeyDown);
  window.removeEventListener('keyup', handlePhysicalKeyUp);
});

defineExpose({
  inputValue,
  keyPressCount,
  specialKeyCount,
  clearInput: () => {
    inputValue.value = '';
    keyPressCount.value = 0;
    specialKeyCount.value = 0;
  }
});
</script>

<style scoped>
.keyboard-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
  min-height: 40vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.keyboard-base {
  min-width: 1085px;
  padding: 20px;
  background-color: rgb(56, 56, 56);
  border-radius: 10px;
  display: grid;
  grid-template-columns: repeat(30, 30px);
  grid-template-rows: repeat(5, 60px);
  grid-gap: 5px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
}

.key {
  background-color: rgb(243, 243, 243);
  border-radius: 5px;
  grid-column: span 2;
  font: 500 20px 'Microsoft YaHei', sans-serif;
  text-align: center;
  padding: 17px;
  border: 2px solid #333;
  cursor: pointer;
  transition: all 0.15s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.key:hover {
  box-shadow: inset 0 0 7px rgba(0, 0, 0, 0.8);
}

.key.active {
  background-color: rgb(70, 160, 250);
  transform: translateY(2px);
}

.key.highlight {
  background-color: rgba(102, 126, 234, 0.3);
  border-color: #667eea;
}

.key.target {
  background-color: #667eea !important;
  color: white;
  box-shadow: 0 0 20px rgba(102, 126, 234, 0.8);
  animation: target-pulse 1s infinite;
}

.key.correct {
  background-color: #10b981 !important;
  color: white;
}

.key.error {
  background-color: #ef4444 !important;
  color: white;
  animation: shake 0.3s ease-in-out;
}

@keyframes target-pulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.05);
  }
}

@keyframes shake {
  0%, 100% {
    transform: translateX(0);
  }
  25% {
    transform: translateX(-5px);
  }
  75% {
    transform: translateX(5px);
  }
}

.key.color {
  background-color: rgb(180, 180, 180);
}

.key.return {
  background-color: rgb(250, 140, 70);
}

.key.space {
  background-color: rgb(250, 140, 70);
}

.key.span-3 {
  grid-column: span 3;
}

.key.span-4 {
  grid-column: span 4;
}

.key.span-5 {
  grid-column: span 5;
}

.key.span-13 {
  grid-column: span 13;
  font-size: 14px;
}

.input-area {
  margin-top: 30px;
  width: 100%;
  max-width: 1085px;
}

.input-textarea {
  width: 100%;
  height: 120px;
  padding: 15px;
  font-size: 16px;
  border-radius: 10px;
  border: 2px solid #ddd;
  resize: none;
  outline: none;
  font-family: 'Microsoft YaHei', sans-serif;
  transition: border-color 0.3s;
}

.input-textarea:focus {
  border-color: #667eea;
}

.input-textarea:disabled {
  background-color: #f5f5f5;
  cursor: not-allowed;
}

.keyboard-stats {
  display: flex;
  gap: 40px;
  margin-top: 20px;
  padding: 15px 30px;
  background-color: rgba(255, 255, 255, 0.9);
  border-radius: 10px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 5px;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #667eea;
}

@media (max-width: 1150px) {
  .keyboard-base {
    min-width: auto;
    width: 100%;
    grid-template-columns: repeat(30, minmax(20px, 1fr));
    grid-template-rows: repeat(5, 45px);
    padding: 15px;
  }
  
  .key {
    font-size: 14px;
    padding: 10px;
  }
  
  .input-area {
    max-width: 100%;
  }
}

@media (max-width: 768px) {
  .keyboard-base {
    grid-template-columns: repeat(30, minmax(15px, 1fr));
    grid-template-rows: repeat(5, 35px);
    grid-gap: 3px;
  }
  
  .key {
    font-size: 12px;
    padding: 5px;
  }
  
  .keyboard-stats {
    gap: 20px;
    padding: 10px 20px;
  }
  
  .stat-value {
    font-size: 18px;
  }
}
</style>