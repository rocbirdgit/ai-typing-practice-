<template>
  <div class="typing-practice" :class="{ 'is-paused': isPaused }">
    <!-- 统计栏 -->
    <div class="stats-bar" role="status" aria-label="打字统计">
      <div class="stat-item">
        <span class="stat-label">总字符</span>
        <span class="stat-value">{{ localStats.totalChars }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">正确</span>
        <span class="stat-value correct">{{ localStats.correctChars }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">错误</span>
        <span class="stat-value error">{{ localStats.errorChars }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">速度</span>
        <span class="stat-value">{{ localStats.charsPerMinute }} 字/分钟</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">正确率</span>
        <span class="stat-value">{{ localStats.accuracy }}%</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">用时</span>
        <span class="stat-value">{{ formatTime(timer.elapsedTime.value) }}</span>
      </div>
    </div>

    <!-- 进度条 -->
    <el-progress 
      :percentage="localStats.progressPercent" 
      :stroke-width="12"
      :show-text="true"
      :format="(percentage) => percentage + '%'"
      status="success"
    />

    <!-- 控制按钮 -->
    <div v-if="showControls" class="controls" role="group" aria-label="控制按钮">
      <el-button 
        type="primary" 
        :loading="buttonLoading"
        @click="handleReset"
        aria-label="重新开始练习"
      >
        重新开始
      </el-button>
      <el-button 
        v-if="showNewTextButton"
        type="default" 
        :loading="buttonLoading"
        @click="handleLoadNew"
        aria-label="加载新文章"
      >
        换一篇
      </el-button>
      <el-button 
        type="info" 
        @click="togglePause"
        :disabled="localStats.totalChars === 0"
        aria-label="暂停或继续练习"
      >
        {{ isPaused ? '继续' : '暂停' }}
      </el-button>
    </div>

    <!-- 打字区域 -->
    <div 
      ref="typingAreaRef" 
      class="typing-area" 
      role="main" 
      aria-label="打字练习区域"
    >
      <div 
        v-for="(group, groupIndex) in textGroups" 
        :key="groupIndex" 
        class="typing-group"
        :class="{ 
          'completed': isGroupCompleted(groupIndex), 
          'current': isGroupCurrent(groupIndex),
          'has-error': getGroupErrorCount(groupIndex) > 0,
          'is-paragraph-separator': group.source.length === 0
        }"
      >
        <template v-if="group.source.length > 0">
          <div class="source-line" :class="{ 'completed': isGroupCompleted(groupIndex) }">
            <span 
              v-for="(char, charIndex) in group.source" 
              :key="charIndex"
              :class="getCharClass(group, charIndex)"
              :aria-label="`字符${charIndex + 1}${group.userInput[charIndex] === char ? '正确' : group.userInput[charIndex] ? '错误' : '未输入'}`"
            >{{ char }}</span>
          </div>
          <textarea
            v-model="group.userInput"
            class="typing-input"
            :class="{
              'focused': activeInputIndex === groupIndex,
              'completed': isGroupCompleted(groupIndex),
              'has-error': getGroupErrorCount(groupIndex) > 0
            }"
            @input="handleInput(groupIndex)"
            @keydown="handleKeyDown($event, groupIndex)"
            @paste="handlePaste($event)"
            @cut="handleCut($event)"
            @copy="handleCopy($event)"
            @drop="handleDrop($event)"
            @contextmenu="handleContextMenu($event)"
            @focus="handleFocus($event, groupIndex)"
            :disabled="isGroupLocked(groupIndex)"
            autocomplete="off"
            autocorrect="off"
            autocapitalize="off"
            spellcheck="false"
            onpaste="return false"
            oncut="return false"
            oncopy="return false"
            oncontextmenu="return false"
            ondrop="return false"
            :placeholder="isGroupCurrent(groupIndex) ? '开始输入...' : ''"
            :aria-label="`输入框${groupIndex + 1}`"
            :aria-describedby="`hint-${groupIndex}`"
          ></textarea>
          <span :id="`hint-${groupIndex}`" class="sr-only">
            {{ isGroupCompleted(groupIndex) ? '已完成' : isGroupCurrent(groupIndex) ? '当前输入区域' : '尚未解锁' }}
          </span>
        </template>
      </div>
    </div>

    <!-- 结果弹窗 -->
    <el-dialog 
      v-model="showResultModal" 
      title="练习完成！"
      :width="dialogWidth"
      :close-on-click-modal="false"
      aria-modal="true"
      aria-labelledby="result-title"
    >
      <div id="result-title" class="result-modal">
        <div class="result-header">
          <div class="result-icon">🎉</div>
          <h2>练习完成！</h2>
        </div>
        <div class="result-stats">
          <div class="result-row">
            <span class="result-label">总字符数</span>
            <span class="result-value">{{ localStats.totalChars }}</span>
          </div>
          <div class="result-row">
            <span class="result-label">正确字符</span>
            <span class="result-value correct">{{ localStats.correctChars }}</span>
          </div>
          <div class="result-row">
            <span class="result-label">错误字符</span>
            <span class="result-value error">{{ localStats.errorChars }}</span>
          </div>
          <div class="result-row">
            <span class="result-label">打字速度</span>
            <span class="result-value">{{ localStats.charsPerMinute }} 字/分钟</span>
          </div>
          <div class="result-row">
            <span class="result-label">正确率</span>
            <span class="result-value">{{ localStats.accuracy }}%</span>
          </div>
          <div class="result-row">
            <span class="result-label">用时</span>
            <span class="result-value">{{ formatTime(timer.elapsedTime.value) }}</span>
          </div>
          <div class="result-row">
            <span class="result-label">峰值速度</span>
            <span class="result-value">{{ peakSpeed }} 字/分钟</span>
          </div>
          
          <div v-if="showAdvancedStats" class="result-section">
            <div class="result-section-title">进阶分析</div>
            
            <div class="result-row">
              <span class="result-label">退格键次数</span>
              <span class="result-value">{{ localStats.backspaceCount }}</span>
            </div>
            <div class="result-row">
              <span class="result-label">首次正确率</span>
              <span class="result-value">{{ localStats.firstTryAccuracy }}%</span>
            </div>
            <div class="result-row">
              <span class="result-label">平均按键间隔</span>
              <span class="result-value">{{ localStats.avgKeyInterval }} ms</span>
            </div>
            
            <div class="result-row">
              <span class="result-label">速度对比</span>
              <span class="result-value">
                <span :class="{ 'speed-down': localStats.secondHalfSpeed < localStats.firstHalfSpeed * 0.8 }">
                  前半段 {{ localStats.firstHalfSpeed }}
                </span>
                <span class="speed-separator">/</span>
                <span :class="{ 'speed-up': localStats.secondHalfSpeed > localStats.firstHalfSpeed * 1.2 }">
                  后半段 {{ localStats.secondHalfSpeed }} 字/分钟
                </span>
              </span>
            </div>
            
            <div class="result-row">
              <span class="result-label">错误分布</span>
              <span class="result-value">
                <span class="error-type">中文 {{ localStats.errorByType.chinese }}</span>
                <span class="error-type">英文 {{ localStats.errorByType.english }}</span>
                <span class="error-type">数字 {{ localStats.errorByType.number }}</span>
                <span class="error-type">标点 {{ localStats.errorByType.punctuation }}</span>
              </span>
            </div>
            
            <div v-if="localStats.frequentErrors.length > 0" class="result-row">
              <span class="result-label">高频错字</span>
              <span class="result-value">
                <span 
                  v-for="(err, index) in localStats.frequentErrors.slice(0, 5)" 
                  :key="index" 
                  class="error-char"
                >
                  {{ err.char }}({{ err.count }})
                </span>
              </span>
            </div>
          </div>
        </div>
      </div>
      <template #footer>
        <slot name="footer">
          <el-button @click="handleReset">再来一次</el-button>
          <el-button v-if="showNewTextButton" type="primary" @click="handleLoadNew">换一篇文章</el-button>
          <el-button 
            v-if="showAiAnalysisButton" 
            type="success" 
            :loading="aiAnalyzing"
            @click="handleAiAnalysis"
          >
            AI 分析
          </el-button>
        </slot>
      </template>
    </el-dialog>

    <!-- 恢复进度确认对话框 -->
    <el-dialog
      v-model="showRestoreDialog"
      title="检测到未完成的练习"
      width="450px"
      :close-on-click-modal="false"
      :show-close="false"
    >
      <div class="restore-dialog">
        <p class="restore-desc">
          发现你有一个未完成的打字练习，是否继续之前的进度？
        </p>
        <div class="restore-stats">
          <div class="restore-stat">
            <span class="restore-label">进度</span>
            <span class="restore-value">{{ restoreProgress }}%</span>
          </div>
          <div class="restore-stat">
            <span class="restore-label">已用时间</span>
            <span class="restore-value">{{ formatTime(restoreElapsedTime) }}</span>
          </div>
        </div>
      </div>
      <template #footer>
        <el-button @click="handleDeclineRestore">重新开始</el-button>
        <el-button type="primary" @click="handleConfirmRestore">继续练习</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * TypingPractice - 可复用的打字练习组件
 * 
 * @description 
 * 提供完整的打字练习功能，包括文本显示、输入处理、实时统计、完成弹窗等
 * 支持通过 props 传入文本或由父组件控制，支持多种配置选项
 * 
 * @example
 * // 基础用法 - 传入文本
 * <TypingPractice text="要练习的文本内容" />
 * 
 * // 高级用法 - 完整配置
 * <TypingPractice 
 *   text="要练习的文本"
 *   :show-controls="true"
 *   :show-advanced-stats="true"
 *   dialog-width="600px"
 *   @complete="onComplete"
 *   @reset="onReset"
 * />
 */
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue';
import { ElMessage, ElMessageBox, ElProgress, ElButton, ElDialog } from 'element-plus';
import { 
  splitTextIntoGroups, 
  formatTime, 
  calculateStats, 
  sanitizeInput,
  isLineComplete,
  getCurrentGroupIndex,
  isGroupLocked as utilsIsGroupLocked,
  getCharClass as utilsGetCharClass,
  clearCharWidthCache,
  saveTypingSession,
  restoreTypingSession,
  clearTypingSession,
  hasValidTypingSession
} from '@/utils/typing';
import { useTimer } from '@/composables/keyboard/useTimer';
import { useKeyboard } from '@/composables/keyboard/useKeyboard';

// Props 定义
const props = defineProps({
  /**
   * 练习文本内容
   * 如果提供，将自动初始化练习
   */
  text: {
    type: String,
    default: ''
  },
  /**
   * 当前文章对象（包含 practice_type 等信息）
   */
  article: {
    type: Object,
    default: null
  },
  /**
   * 是否显示控制按钮（重新开始、换一篇等）
   */
  showControls: {
    type: Boolean,
    default: true
  },
  /**
   * 是否显示换一篇按钮
   */
  showNewTextButton: {
    type: Boolean,
    default: false
  },
  /**
   * 是否显示高级统计（退格次数、首次正确率等）
   */
  showAdvancedStats: {
    type: Boolean,
    default: true
  },
  /**
   * 结果弹窗宽度
   */
  dialogWidth: {
    type: String,
    default: '550px'
  },
  /**
   * 是否禁用快捷键
   */
  disableShortcuts: {
    type: Boolean,
    default: false
  },
  /**
   * 是否显示 AI 分析按钮
   */
  showAiAnalysisButton: {
    type: Boolean,
    default: true
  },
  /**
   * 完成后是否自动弹出结果弹窗
   * @description 设为 false 时，完成后只触发 complete 事件，不显示弹窗
   */
  autoShowResult: {
    type: Boolean,
    default: true
  }
});

// Emits 定义
const emit = defineEmits([
  /**
   * 练习完成时触发
   * @param {Object} stats - 完成时的统计数据
   */
  'complete',
  /**
   * 重置练习时触发
   */
  'reset',
  /**
   * 加载新文本时触发（用于外部获取新文本）
   */
  'loadNew',
  /**
   * 统计数据更新时触发（节流）
   */
  'statsUpdate',
  /**
   * 输入开始时触发（用于启动计时器等）
   */
  'typingStart',
  /**
   * 点击 AI 分析按钮时触发
   * @param {Object} stats - 当前统计数据
   * @param {number} articleId - 当前文章ID
   * @param {string} practiceType - 当前练习类型
   */
  'aiAnalysis'
]);

// 组件状态
const textGroups = ref([]);
const activeInputIndex = ref(0);
const showResultModal = ref(false);
const isPaused = ref(false);
const peakSpeed = ref(0);
const typingAreaRef = ref(null);
const containerWidth = ref(0);
const backspaceCount = ref(0);
const keyTimestamps = ref([]);
const buttonLoading = ref(false);
const originalText = ref('');
const aiAnalyzing = ref(false);

// 恢复进度相关状态
const showRestoreDialog = ref(false);
const pendingSession = ref(null);
const restoreProgress = ref(0);
const restoreElapsedTime = ref(0);

let saveSessionTimer = null;
const SAVE_SESSION_THROTTLE_MS = 1000;

let resizeObserver = null;
let resizeDebounceTimer = null;

// 计时器
const timer = useTimer();

// 本地统计数据
const localStats = computed(() => {
  return calculateStats(
    textGroups.value, 
    timer.elapsedTime.value, 
    timer.startTime.value,
    backspaceCount.value,
    keyTimestamps.value
  );
});

// 监听速度更新峰值
// 引入节流时间戳，避免高频emit
let lastStatsUpdateAt = 0;
const STATS_UPDATE_THROTTLE_MS = 500;
watch(() => localStats.value.charsPerMinute, (newSpeed) => {
  if (newSpeed > peakSpeed.value) {
    peakSpeed.value = newSpeed;
  }

  // 节流触发 statsUpdate 事件，避免每帧触发造成不必要的渲染
  const now = Date.now();
  if (now - lastStatsUpdateAt >= STATS_UPDATE_THROTTLE_MS) {
    lastStatsUpdateAt = now;
    emit('statsUpdate', localStats.value);
  }
});

// 监听完成状态
// 引入完成状态标记，避免重复触发 complete 事件
let isCompleted = false;
watch(() => localStats.value.progressPercent, (newPercent) => {
  if (newPercent >= 100 && !isCompleted) {
    isCompleted = true;
    timer.stop();
    clearTypingSession();
    emit('complete', localStats.value);
  }
});

/**
 * 初始化文本分组
 */
const initText = (text, width = null) => {
  if (!text) return;

  originalText.value = text;
  const actualWidth = width || containerWidth.value || typingAreaRef.value?.clientWidth || 0;
  textGroups.value = splitTextIntoGroups(text, actualWidth);
  activeInputIndex.value = 0;
  peakSpeed.value = 0;
  showResultModal.value = false;
  backspaceCount.value = 0;
  keyTimestamps.value = [];
  isCompleted = false;
  timer.reset();
};

/**
 * 获取已输入的全部文本
 */
const getTypedText = () => {
  return textGroups.value
    .map(group => group.userInput || '')
    .join('');
};

/**
 * 节流保存打字会话到 localStorage
 */
const throttleSaveSession = () => {
  if (saveSessionTimer) {
    clearTimeout(saveSessionTimer);
  }
  saveSessionTimer = setTimeout(() => {
    saveCurrentSession();
  }, SAVE_SESSION_THROTTLE_MS);
};

/**
 * 立即保存当前会话
 */
const saveCurrentSession = () => {
  if (!originalText.value || localStats.value.totalChars === 0) return;

  const articleId = props.article?.id ?? null;
  const typedText = getTypedText();

  if (typedText.length === 0) return;

  saveTypingSession({
    articleId,
    articleContent: originalText.value,
    typedText,
    startTime: timer.startTime.value,
    elapsedTime: timer.elapsedTime.value,
    errorCount: localStats.value.errorChars,
    isPaused: isPaused.value,
    backspaceCount: backspaceCount.value
  });
};

/**
 * 从会话恢复打字状态
 */
const restoreFromSession = (session) => {
  if (!session || !session.articleContent) return;

  const actualWidth = containerWidth.value || typingAreaRef.value?.clientWidth || 0;
  textGroups.value = splitTextIntoGroups(session.articleContent, actualWidth);
  originalText.value = session.articleContent;

  let remainingTyped = session.typedText;
  let currentGroupIdx = 0;

  for (let i = 0; i < textGroups.value.length; i++) {
    const group = textGroups.value[i];
    const groupLen = group.source.length;

    if (remainingTyped.length >= groupLen) {
      group.userInput = remainingTyped.slice(0, groupLen);
      group.completed = true;
      let errCount = 0;
      for (let j = 0; j < groupLen; j++) {
        if (group.userInput[j] !== group.source[j]) {
          errCount++;
        }
      }
      group.errorCount = errCount;
      remainingTyped = remainingTyped.slice(groupLen);
      currentGroupIdx = i + 1;
    } else {
      group.userInput = remainingTyped;
      let errCount = 0;
      for (let j = 0; j < remainingTyped.length; j++) {
        if (group.userInput[j] !== group.source[j]) {
          errCount++;
        }
      }
      group.errorCount = errCount;
      group.completed = false;
      currentGroupIdx = i;
      remainingTyped = '';
      break;
    }
  }

  activeInputIndex.value = Math.min(currentGroupIdx, textGroups.value.length - 1);
  backspaceCount.value = session.backspaceCount || 0;

  if (session.startTime && session.elapsedTime !== undefined) {
    const elapsedMs = session.elapsedTime * 1000;
    timer.startTime.value = Date.now() - elapsedMs;
  } else if (session.startTime) {
    timer.startTime.value = session.startTime;
  }

  if (session.isPaused) {
    isPaused.value = true;
    timer.pause();
  } else {
    isPaused.value = false;
    if (session.startTime || session.elapsedTime > 0) {
      timer.start();
    }
  }

  isCompleted = false;
};

/**
 * 确认恢复进度
 */
const handleConfirmRestore = () => {
  if (!pendingSession.value) return;

  restoreFromSession(pendingSession.value);
  showRestoreDialog.value = false;
  pendingSession.value = null;

  nextTick(() => {
    scrollToGroup(activeInputIndex.value);
    requestAnimationFrame(() => {
      const inputs = typingAreaRef.value?.querySelectorAll('.typing-input:not(:disabled)');
      if (inputs && inputs.length > 0) {
        const inputIdx = Math.min(activeInputIndex.value, inputs.length - 1);
        inputs[inputIdx]?.focus();
        inputs[inputIdx]?.setSelectionRange(
          inputs[inputIdx].value?.length || 0,
          inputs[inputIdx].value?.length || 0
        );
      }
    });
  });

  ElMessage.success('已恢复练习进度');
};

/**
 * 拒绝恢复进度，重新开始
 */
const handleDeclineRestore = () => {
  clearTypingSession();
  showRestoreDialog.value = false;
  pendingSession.value = null;

  if (originalText.value) {
    initText(originalText.value);
    nextTick(() => {
      const firstInput = typingAreaRef.value?.querySelector('.typing-input');
      firstInput?.focus();
    });
  }
};

/**
 * 处理重新开始
 */
const handleReset = () => {
  emit('reset');
  clearTypingSession();
  if (originalText.value) {
    initText(originalText.value);
    nextTick(() => {
      const firstInput = typingAreaRef.value?.querySelector('.typing-input');
      firstInput?.focus();
    });
  }
};

/**
 * 处理加载新文本
 */
const handleLoadNew = () => {
  emit('loadNew');
};

/**
 * 处理 AI 分析按钮点击
 */
const handleAiAnalysis = () => {
  aiAnalyzing.value = true;
  const articleId = props.article?.id || null;
  const practiceType = props.article?.practice_type || 'general';
  emit('aiAnalysis', localStats.value, articleId, practiceType);
};

/**
 * 设置 AI 分析状态
 * @param {boolean} analyzing - 是否正在分析
 */
const setAiAnalyzing = (analyzing) => {
  aiAnalyzing.value = analyzing;
};

// 分组状态判断函数
const isGroupCompleted = (groupIndex) => {
  return textGroups.value[groupIndex]?.completed || false;
};

const isGroupCurrent = (groupIndex) => {
  const currentIdx = getCurrentGroupIndex(textGroups.value);
  return currentIdx === groupIndex;
};

const isGroupLocked = (groupIndex) => {
  return utilsIsGroupLocked(textGroups.value, groupIndex);
};

const getCharClass = (group, charIndex) => {
  return utilsGetCharClass(group, charIndex);
};

const getGroupErrorCount = (groupIndex) => {
  const group = textGroups.value[groupIndex];
  if (!group) return 0;
  let count = 0;
  const minLength = Math.min(group.source.length, group.userInput.length);
  for (let i = 0; i < minLength; i++) {
    if (group.userInput[i] !== group.source[i]) {
      count++;
    }
  }
  count += Math.max(0, group.userInput.length - group.source.length);
  return count;
};

/**
 * 处理输入
 */
const handleInput = (groupIndex) => {
  const group = textGroups.value[groupIndex];
  if (!group || group.completed) return;

  group.userInput = sanitizeInput(group.userInput, group.source);

  let errorCount = 0;
  const minLength = Math.min(group.source.length, group.userInput.length);
  for (let i = 0; i < minLength; i++) {
    if (group.userInput[i] !== group.source[i]) {
      errorCount++;
    }
  }
  group.errorCount = errorCount;

  if (isLineComplete(group)) {
    group.completed = true;
    focusNextInput(groupIndex);
    return;
  }

  if (!timer.startTime.value) {
    timer.start();
    emit('typingStart');
  }

  throttleSaveSession();

  requestAnimationFrame(() => {
    scrollToGroup(groupIndex, true);
  });
};

/**
 * 处理键盘事件
 */
const handleKeyDown = (event, groupIndex) => {
  const group = textGroups.value[groupIndex];
  const inputEl = event.target;

  if (!group || group.completed) return;

  // 阻止所有粘贴相关的快捷键 (Ctrl+V, Ctrl+Shift+V, Ctrl+Insert 等)
  // 包括 macOS 的 Cmd+V 组合键
  if (
    (event.ctrlKey && (event.key === 'v' || event.key === 'V')) ||
    (event.ctrlKey && event.shiftKey && (event.key === 'v' || event.key === 'V')) ||
    (event.ctrlKey && event.key === 'Insert') ||
    (event.metaKey && (event.key === 'v' || event.key === 'V')) ||
    (event.shiftKey && event.key === 'Insert')
  ) {
    event.preventDefault();
    event.stopPropagation();
    return;
  }

  // 阻止剪切和复制快捷键，防止用户从其他来源粘贴到输入框
  if (
    (event.ctrlKey && (event.key === 'x' || event.key === 'X')) ||
    (event.ctrlKey && (event.key === 'c' || event.key === 'C')) ||
    (event.metaKey && (event.key === 'x' || event.key === 'X')) ||
    (event.metaKey && (event.key === 'c' || event.key === 'C'))
  ) {
    event.preventDefault();
    event.stopPropagation();
    return;
  }

  keyTimestamps.value.push(Date.now());

  if (event.key === 'Backspace') {
    backspaceCount.value++;
  }

  if (event.key === 'Tab') {
    event.preventDefault();
    return;
  }

  const cursorPos = inputEl?.selectionStart ?? group.userInput.length;

  if (cursorPos < group.userInput.length) {
    const allowedKeys = ['Backspace', 'Delete', 'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'];
    if (!allowedKeys.includes(event.key)) {
      nextTick(() => {
        inputEl?.setSelectionRange(group.userInput.length, group.userInput.length);
      });
    }
  }

  if (event.key === 'Enter') {
    if (group.userInput.length >= group.source.length) {
      event.preventDefault();
      group.completed = true;
      focusNextInput(groupIndex);
    }
  }
};

/**
 * 阻止粘贴事件
 * @description 拦截所有粘贴操作，确保用户必须手动输入每个字符
 */
const handlePaste = (event) => {
  event.preventDefault();
  event.stopPropagation();
  return false;
};

/**
 * 阻止剪切事件
 */
const handleCut = (event) => {
  event.preventDefault();
  event.stopPropagation();
  return false;
};

/**
 * 阻止复制事件
 */
const handleCopy = (event) => {
  event.preventDefault();
  event.stopPropagation();
  return false;
};

/**
 * 阻止拖放事件
 */
const handleDrop = (event) => {
  event.preventDefault();
  event.stopPropagation();
  return false;
};

/**
 * 阻止右键菜单显示
 * @description 阻止右键菜单出现，从而阻止通过菜单执行粘贴操作
 */
const handleContextMenu = (event) => {
  event.preventDefault();
  event.stopPropagation();
  return false;
};

/**
 * 处理焦点
 */
const handleFocus = (event, groupIndex) => {
  activeInputIndex.value = groupIndex;
};

/**
 * 聚焦下一个输入框
 */
const focusNextInput = (currentIndex) => {
  const nextIndex = currentIndex + 1;
  if (nextIndex < textGroups.value.length) {
    nextTick(() => {
      const inputs = typingAreaRef.value?.querySelectorAll('.typing-input');
      if (inputs && inputs[nextIndex]) {
        scrollToGroup(nextIndex);
        requestAnimationFrame(() => {
          inputs[nextIndex].focus();
          activeInputIndex.value = nextIndex;
          const cursorPos = inputs[nextIndex].value?.length || 0;
          inputs[nextIndex].setSelectionRange(cursorPos, cursorPos);
        });
      }
    });
  } else {
    timer.stop();
    if (props.autoShowResult) {
      showResultModal.value = true;
    }
  }
};

/**
 * 滚动到指定分组
 * @param groupIndex - 要滚动到的分组索引
 * @param reFocus - 是否在滚动后重新聚焦当前输入框
 */
const scrollToGroup = (groupIndex, reFocus = false) => {
  const groupEl = typingAreaRef.value?.querySelector(`.typing-group:nth-child(${groupIndex + 1})`);
  if (groupEl) {
    groupEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
    
    if (reFocus) {
      requestAnimationFrame(() => {
        const inputs = typingAreaRef.value?.querySelectorAll('.typing-input');
        const currentInput = inputs?.[activeInputIndex.value];
        if (currentInput && document.activeElement !== currentInput) {
          currentInput.focus();
          const cursorPos = currentInput.value?.length || 0;
          currentInput.setSelectionRange(cursorPos, cursorPos);
        }
      });
    }
  }
};

/**
 * 切换暂停状态
 */
const togglePause = () => {
  if (isPaused.value) {
    timer.resume();
    isPaused.value = false;
    const inputs = typingAreaRef.value?.querySelectorAll('.typing-input:not(:disabled)');
    inputs?.[0]?.focus();
  } else {
    timer.pause();
    isPaused.value = true;
  }
};

/**
 * 处理容器宽度变化
 */
const handleResize = () => {
  if (resizeDebounceTimer) {
    clearTimeout(resizeDebounceTimer);
  }
  
  resizeDebounceTimer = setTimeout(() => {
    if (!typingAreaRef.value) return;
    
    const newWidth = typingAreaRef.value.clientWidth;
    
    if (Math.abs(newWidth - containerWidth.value) > 20) {
      containerWidth.value = newWidth;
      clearCharWidthCache();
      
      if (originalText.value) {
        initText(originalText.value, newWidth);
        nextTick(() => {
          const firstInput = typingAreaRef.value?.querySelector('.typing-input');
          firstInput?.focus();
        });
      }
    }
  }, 200);
};

/**
 * 设置 ResizeObserver
 */
const setupResizeObserver = () => {
  if (!typingAreaRef.value) return;
  
  containerWidth.value = typingAreaRef.value.clientWidth;
  
  resizeObserver = new ResizeObserver(() => {
    handleResize();
  });
  
  resizeObserver.observe(typingAreaRef.value);
};

/**
 * 键盘快捷键处理
 */
useKeyboard({
  onCtrlR: !props.disableShortcuts ? handleReset : undefined,
  onCtrlN: !props.disableShortcuts ? handleLoadNew : undefined,
  onEscape: !props.disableShortcuts ? togglePause : undefined
});

// 暴露给父组件的方法和属性
defineExpose({
  /**
   * 重置练习
   */
  reset: handleReset,
  /**
   * 加载新文本
   */
  loadText: initText,
  /**
   * 获取当前统计数据
   */
  getStats: () => localStats.value,
  /**
   * 获取峰值速度
   */
  getPeakSpeed: () => peakSpeed.value,
  /**
   * 暂停练习
   */
  pause: () => {
    timer.pause();
    isPaused.value = true;
  },
  /**
   * 继续练习
   */
  resume: () => {
    timer.resume();
    isPaused.value = false;
  },
  /**
   * 显示结果弹窗
   */
  showResult: () => {
    showResultModal.value = true;
  },
  /**
   * 关闭结果弹窗
   * @description 用于在打开其他弹窗（如 AI 分析结果）时关闭当前弹窗
   */
  closeResultModal: () => {
    showResultModal.value = false;
  },
  /**
   * 获取练习文本
   */
  getOriginalText: () => originalText.value,
  /**
   * 设置 AI 分析状态
   */
  setAiAnalyzing: setAiAnalyzing
});

onMounted(() => {
  nextTick(() => {
    setupResizeObserver();
  });

  if (props.text) {
    const articleId = props.article?.id ?? null;
    const session = restoreTypingSession(articleId);

    if (session && session.articleContent === props.text) {
      originalText.value = props.text;
      pendingSession.value = session;

      if (session.articleContent.length > 0) {
        restoreProgress.value = Math.min(
          100,
          Math.round((session.typedText.length / session.articleContent.length) * 100)
        );
      } else {
        restoreProgress.value = 0;
      }
      restoreElapsedTime.value = session.elapsedTime || 0;
      showRestoreDialog.value = true;
    } else {
      clearTypingSession();
      initText(props.text);
      nextTick(() => {
        const firstInput = typingAreaRef.value?.querySelector('.typing-input');
        firstInput?.focus();
      });
    }
  }
});

onUnmounted(() => {
  if (resizeObserver) {
    resizeObserver.disconnect();
    resizeObserver = null;
  }
  
  if (resizeDebounceTimer) {
    clearTimeout(resizeDebounceTimer);
    resizeDebounceTimer = null;
  }

  if (saveSessionTimer) {
    clearTimeout(saveSessionTimer);
    saveSessionTimer = null;
  }

  saveCurrentSession();
  
  clearCharWidthCache();
});

// 监听 props.text 变化
watch(() => props.text, (newText) => {
  if (newText) {
    const articleId = props.article?.id ?? null;
    const session = restoreTypingSession(articleId);

    if (session && session.articleContent === newText) {
      originalText.value = newText;
      pendingSession.value = session;

      if (session.articleContent.length > 0) {
        restoreProgress.value = Math.min(
          100,
          Math.round((session.typedText.length / session.articleContent.length) * 100)
        );
      } else {
        restoreProgress.value = 0;
      }
      restoreElapsedTime.value = session.elapsedTime || 0;
      showRestoreDialog.value = true;
    } else {
      clearTypingSession();
      initText(newText);
      nextTick(() => {
        const firstInput = typingAreaRef.value?.querySelector('.typing-input');
        firstInput?.focus();
      });
    }
  }
});
</script>

<style scoped>
.typing-practice {
  --primary-color: #3b82f6;
  --success-color: #009944;
  --error-color: #ff4d4f;
  --warning-color: #faad14;
  --text-primary: #333;
  --text-secondary: #666;
  --text-muted: #999;
  --bg-primary: #fff;
  --bg-secondary: #fafafa;
  --bg-tertiary: #fff8e6;
  --border-color: #e0e0e0;
  --shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  --transition-fast: all 0.1s ease;
  --transition-normal: all 0.3s ease;

  max-width: 1000px;
  margin: 0 auto;
  padding: 16px;
  font-family: 'Consolas', 'Monaco', monospace;
  overflow: hidden;
}

.typing-practice.is-paused {
  opacity: 0.8;
}

.stats-bar {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.stat-item {
  text-align: center;
  min-width: 70px;
}

.stat-label {
  display: block;
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.stat-value {
  font-size: 20px;
  font-weight: bold;
  color: var(--text-primary);
}

.stat-value.correct {
  color: var(--success-color);
}

.stat-value.error {
  color: var(--error-color);
}

.typing-area {
  background-color: var(--bg-primary);
  border-radius: 12px;
  padding: 16px;
  box-shadow: var(--shadow);
  max-height: 60vh;
  overflow-y: auto;
  overflow-x: hidden;
}

.typing-group {
  margin-bottom: 12px;
  transition: var(--transition-normal);
  border-radius: 8px;
  padding: 8px;
}

.typing-group:last-child {
  margin-bottom: 0;
}

.typing-group.is-paragraph-separator {
  margin-bottom: 24px;
  padding: 0;
  border-radius: 0;
  background-color: transparent;
}

.typing-group.is-paragraph-separator:last-child {
  margin-bottom: 0;
}

.typing-group.completed {
  opacity: 0.7;
  animation: fadeComplete 0.3s ease;
}

@keyframes fadeComplete {
  0% { background-color: rgba(0, 153, 68, 0.2); }
  100% { background-color: transparent; }
}

.typing-group.current {
  background-color: var(--bg-secondary);
  animation: pulseCurrent 1.5s ease-in-out infinite;
}

@keyframes pulseCurrent {
  0%, 100% { box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.2); }
  50% { box-shadow: 0 0 0 8px rgba(59, 130, 246, 0); }
}

.typing-group.has-error {
  background-color: rgba(255, 77, 79, 0.05);
}

.source-line {
  background-color: var(--bg-tertiary);
  padding: 12px 16px;
  border-radius: 6px;
  font-size: 16px;
  font-family: 'Consolas', 'Monaco', monospace;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-all;
  overflow-wrap: break-word;
  min-height: 42px;
  box-sizing: border-box;
  letter-spacing: -0.5px;
}

.source-line span {
  transition: var(--transition-fast);
  letter-spacing: normal;
}

.char-untyped {
  color: var(--text-secondary);
}

.char-correct {
  color: var(--success-color);
}

.char-error {
  color: var(--error-color);
  background-color: rgba(255, 77, 79, 0.3);
  border-radius: 2px;
  animation: shakeError 0.3s ease;
}

@keyframes shakeError {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-2px); }
  75% { transform: translateX(2px); }
}

.char-completed {
  color: var(--success-color);
  background-color: rgba(0, 153, 68, 0.1);
}

.typing-input {
  width: 100%;
  min-height: 42px;
  padding: 12px 16px;
  font-size: 16px;
  font-family: inherit;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
  overflow-wrap: break-word;
  word-wrap: break-word;
  border: 2px solid var(--border-color);
  border-radius: 6px;
  outline: none;
  transition: var(--transition-normal);
  background-color: var(--bg-primary);
  resize: none;
  box-sizing: border-box;
}

.typing-input:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.typing-input.completed {
  border-color: var(--success-color);
  background-color: rgba(0, 153, 68, 0.05);
}

.typing-input.has-error:focus {
  border-color: var(--error-color);
  box-shadow: 0 0 0 3px rgba(255, 77, 79, 0.1);
}

.typing-input:disabled {
  background-color: #f5f5f5;
  cursor: not-allowed;
  opacity: 0.6;
}

.controls {
  display: flex;
  justify-content: center;
  gap: 12px;
  margin-top: 20px;
  flex-wrap: wrap;
}

.result-modal {
  padding: 16px;
}

.result-header {
  text-align: center;
  margin-bottom: 24px;
}

.result-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.result-header h2 {
  margin: 0;
  color: var(--text-primary);
}

.result-stats {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.result-row {
  display: flex;
  justify-content: space-between;
  padding: 8px 16px;
  background-color: var(--bg-secondary);
  border-radius: 6px;
}

.result-label {
  color: var(--text-secondary);
}

.result-value {
  font-weight: bold;
  color: var(--text-primary);
}

.result-value.correct {
  color: var(--success-color);
}

.result-value.error {
  color: var(--error-color);
}

.result-section {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid var(--border-color);
}

.result-section-title {
  font-size: 14px;
  font-weight: bold;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.speed-separator {
  margin: 0 8px;
  color: var(--text-muted);
}

.speed-up {
  color: var(--success-color);
}

.speed-down {
  color: var(--error-color);
}

.error-type {
  margin-right: 12px;
  font-size: 12px;
  padding: 2px 8px;
  background-color: var(--bg-tertiary);
  border-radius: 4px;
}

.error-char {
  margin-right: 8px;
  font-size: 12px;
  padding: 2px 6px;
  background-color: rgba(255, 77, 79, 0.1);
  color: var(--error-color);
  border-radius: 4px;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  border: 0;
}

.typing-area::-webkit-scrollbar {
  width: 0;
  height: 0;
  background: transparent;
}

.typing-area::-webkit-scrollbar-track {
  background: transparent;
}

.typing-area::-webkit-scrollbar-thumb {
  background: transparent;
}

.typing-area {
  -ms-overflow-style: none;
  scrollbar-width: none;
}

.restore-dialog {
  padding: 8px 0;
}

.restore-desc {
  color: #374151;
  font-size: 15px;
  margin: 0 0 20px 0;
  line-height: 1.6;
}

.restore-stats {
  display: flex;
  gap: 16px;
  justify-content: center;
}

.restore-stat {
  flex: 1;
  text-align: center;
  padding: 16px 12px;
  background-color: #F9FAFB;
  border-radius: 8px;
}

.restore-label {
  display: block;
  font-size: 13px;
  color: #6B7280;
  margin-bottom: 6px;
}

.restore-value {
  font-size: 20px;
  font-weight: bold;
  color: #111827;
}
</style>
