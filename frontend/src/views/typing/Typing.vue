<template>
  <div class="typing-page">
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-overlay" role="status" aria-label="加载中">
      <el-icon class="loading-spinner" :size="40"><Loading /></el-icon>
      <span>加载中...</span>
    </div>

    <!-- 文章标题区域 -->
    <div class="article-header">
      <h2 class="article-title">
        <el-icon class="title-icon"><Document /></el-icon>
        {{ currentArticle?.title || '请选择文章' }}
      </h2>
      <div v-if="currentArticle?.practice_type" class="article-type-tag">
        {{ getPracticeTypeLabel(currentArticle.practice_type) }}
      </div>
    </div>

    <!-- 打字练习组件 -->
    <TypingPractice 
      ref="typingPracticeRef"
      :text="currentText"
      :article="currentArticle"
      :show-controls="true"
      :show-new-text-button="true"
      :show-advanced-stats="true"
      :show-ai-analysis-button="false"
      :auto-show-result="false"
      dialog-width="550px"
      @complete="handleComplete"
      @reset="handleReset"
      @load-new="handleLoadNew"
      @stats-update="handleStatsUpdate"
    />
  </div>
</template>

<script setup>
/**
 * Typing.vue - 文章打字练习页面
 * 
 * @description 
 * 负责从 API 加载文章文本，并传递给 TypingPractice 组件进行打字练习
 * 练习完成后跳转到结果页面展示成绩和 AI 分析
 * 
 * @see TypingPractice
 * @see TypingResult
 */
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import { Loading, Document } from '@element-plus/icons-vue';
import { api } from '@/api';
import { safeParseSessionStorage, TYPING_CONFIG } from '@/utils/typing';
import { sanitizeContent } from '@/utils/sanitize';
import TypingPractice from '@/components/TypingPractice.vue';

const router = useRouter();
const typingPracticeRef = ref(null);
const currentText = ref('');
const currentArticle = ref(null);
const loading = ref(false);

/**
 * 获取练习类型的中文标签
 * @param {string} type - 练习类型标识
 * @returns {string} 中文标签
 */
const getPracticeTypeLabel = (type) => {
  const labels = {
    general: '通用打字',
    pinyin: '拼音输入',
    punctuation: '标点符号',
    long_sentence: '长句输入',
    english_tech: '英文技术'
  };
  return labels[type] || '通用打字';
};

/**
 * 处理文章内容，进行安全过滤和空行处理
 * @param {string} content - 原始文章内容
 * @returns {string} 处理后的内容
 */
const processArticleContent = (content) => {
  if (!content || typeof content !== 'string') {
    return '';
  }
  
  const result = sanitizeContent(content);
  
  if (!result.success) {
    console.warn('文章内容过滤失败:', result.error);
    return '';
  }
  
  if (result.warnings.length > 0) {
    console.warn('文章内容过滤警告:', result.warnings);
  }
  
  return result.text;
};

/**
 * 加载文章
 */
const loadArticle = () => {
  try {
    const customExercise = sessionStorage.getItem('custom_exercise_text');
    if (customExercise) {
      currentArticle.value = { content: customExercise, title: 'AI 生成练习文章' };
      currentText.value = processArticleContent(customExercise);
      sessionStorage.removeItem('custom_exercise_text');
      ElMessage.info('已加载 AI 生成的练习文章');
      return;
    }
    
    const article = safeParseSessionStorage('selected_article');
    if (article) {
      currentArticle.value = article;
      currentText.value = processArticleContent(article.content);
    } else {
      loadDefaultArticle();
    }
  } catch {
    ElMessage.error('加载文章失败');
    loadDefaultArticle();
  }
};

/**
 * 加载默认文章
 */
const loadDefaultArticle = async (attempt = 1) => {
  try {
    loading.value = true;
    const result = await api.articles.list({ page: 1, page_size: 1 });
    if (result.items && result.items.length > 0) {
      currentArticle.value = result.items[0];
      currentText.value = processArticleContent(result.items[0].content);
    } else {
      loadFallbackText();
    }
  } catch (error) {
    console.error('加载文章失败:', error);
    if (attempt < TYPING_CONFIG.RETRY_MAX_ATTEMPTS) {
      await new Promise(resolve => setTimeout(resolve, TYPING_CONFIG.RETRY_DELAY_MS));
      loadDefaultArticle(attempt + 1);
    } else {
      loadFallbackText();
    }
  } finally {
    loading.value = false;
  }
};

/**
 * 加载备用文本
 */
const loadFallbackText = () => {
  const fallbackText = `The quick brown fox jumps over the lazy dog. This sentence contains every letter in the English alphabet. Typing practice is essential for improving keyboard skills and increasing typing speed. Regular practice helps build muscle memory and reduces typing errors. With consistent effort, anyone can become a proficient typist. Keep practicing and you will see improvement over time.`;
  currentArticle.value = { content: fallbackText, title: '默认练习文本' };
  currentText.value = processArticleContent(fallbackText);
  ElMessage.warning('网络不可用，已加载本地默认文本');
};

/**
 * 提交成绩到后端
 * @param {Object} stats - 统计数据
 * @returns {Promise<Object|null>} 提交结果
 */
const submitScoreToBackend = async (stats) => {
  try {
    const errorChars = stats.frequentErrors || [];
    // 过滤掉 null/undefined/空对象元素，并确保 char 和 count 字段存在
    const safeErrorChars = errorChars
      .filter(e => e && typeof e === 'object' && (e.char !== undefined && e.char !== null))
      .map(e => ({
        char: String(e.char),
        count: Number(e.count) || 1
      }));

    const scoreData = {
      wpm: Math.round(Number(stats.charsPerMinute) || 0),
      accuracy: Math.round((Number(stats.accuracy) || 0) * 100) / 100,
      duration: Math.round(Number(stats.elapsedTime) || 0),
      error_chars: safeErrorChars,
      test_type: currentArticle.value?.practice_type === 'en' ? 'en' : 'cn',
      article_id: currentArticle.value?.id || null,
      typed_text: null
    };

    console.log('提交成绩数据:', scoreData);
    const result = await api.typing.submitScore(scoreData);
    console.log('成绩提交成功:', result);
    return result;
  } catch (error) {
    console.error('成绩提交失败:', error);
    return null;
  }
};

/**
 * 保存结果数据到 sessionStorage 并跳转到结果页
 * @param {Object} stats - 统计数据（来自 TypingPractice 的 localStats）
 */
const saveAndNavigateToResult = (stats) => {
  const resultData = {
    stats: {
      wpm: stats.charsPerMinute,
      accuracy: stats.accuracy,
      duration: stats.elapsedTime || 0,
      error_count: stats.errorChars,
      error_chars: stats.frequentErrors || [],
      total_chars: stats.totalChars,
      correct_chars: stats.correctChars,
      test_type: 'cn'
    },
    articleId: currentArticle.value?.id || null,
    practiceType: currentArticle.value?.practice_type || 'general'
  };
  
  sessionStorage.setItem('typing_result', JSON.stringify(resultData));
  router.push('/typing/result');
};

/**
 * 处理练习完成
 * @description 练习完成后提交成绩到后端，保存数据并跳转到结果页面
 * 等待成绩提交完成后再跳转，确保数据不丢失
 */
const handleComplete = async (stats) => {
  console.log('练习完成', stats);
  
  // 提交成绩到后端（等待完成，最多等 3 秒）
  const submitPromise = submitScoreToBackend(stats);
  const timeoutPromise = new Promise(resolve => setTimeout(resolve, 3000));
  
  // 竞速：提交完成或超时， whichever comes first
  const submitResult = await Promise.race([submitPromise, timeoutPromise]);
  
  // 保存提交结果状态，供结果页显示
  sessionStorage.setItem('typing_submit_status', JSON.stringify({
    success: !!submitResult,
    submittedAt: Date.now()
  }));
  
  saveAndNavigateToResult(stats);
};

/**
 * 处理重置
 */
const handleReset = () => {
  console.log('练习重置');
};

/**
 * 处理加载新文本
 */
const handleLoadNew = async () => {
  try {
    const result = await api.articles.list({ page: 1, page_size: 20 });
    if (result.items && result.items.length > 0) {
      const randomIndex = Math.floor(Math.random() * result.items.length);
      currentArticle.value = result.items[randomIndex];
      currentText.value = processArticleContent(result.items[randomIndex].content);
      ElMessage.success('已加载新文章');
    } else {
      ElMessage.warning('暂无可用文章');
    }
  } catch (error) {
    console.error('加载新文章失败:', error);
    ElMessage.error('加载文章失败');
  }
};

/**
 * 处理统计数据更新
 */
const handleStatsUpdate = (stats) => {
  // 可以在这里添加额外的统计处理逻辑
};

onMounted(() => {
  loadArticle();
});
</script>

<style scoped>
.typing-page {
  min-height: 100vh;
  background-color: #f5f5f5;
  padding: 24px 0;
}

/* 文章标题区域 */
.article-header {
  max-width: 900px;
  margin: 0 auto 20px auto;
  padding: 20px 32px;
  background: #ffffff;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.article-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #111827;
  display: flex;
  align-items: center;
  gap: 10px;
}

.title-icon {
  color: #3b82f6;
  font-size: 22px;
}

.article-type-tag {
  padding: 4px 12px;
  background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
  color: #2563eb;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 500;
}

.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(255, 255, 255, 0.95);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  gap: 16px;
}

.loading-spinner {
  animation: rotate 1s linear infinite;
  color: #3b82f6;
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
