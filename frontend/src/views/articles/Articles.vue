<template>
  <div class="articles-page">
    <!-- Toast 提示 -->
    <div v-if="toast.show" class="toast" :class="toast.type">
      {{ toast.message }}
    </div>

    <h2>文章库</h2>
    
    <div class="filters">
      <el-select v-model="filters.lang" placeholder="全部语言" class="filter-select">
        <el-option label="全部语言" value="" />
        <el-option label="中文" value="cn" />
        <el-option label="英文" value="en" />
      </el-select>
      <el-select v-model="filters.difficulty" placeholder="全部难度" class="filter-select">
        <el-option label="全部难度" value="" />
        <el-option label="简单" value="easy" />
        <el-option label="中等" value="medium" />
        <el-option label="困难" value="hard" />
      </el-select>
      <el-input v-model="filters.search" placeholder="搜索文章..." class="filter-input" @keyup.enter="loadArticles" />
      <el-button type="primary" @click="loadArticles">搜索</el-button>
      <el-button type="success" @click="openCustomModal">+ 新建文章</el-button>
    </div>

    <div class="article-grid">
      <!-- 已保存的自定义文章 -->
      <el-card
        v-for="custom in savedCustomArticles"
        :key="custom.id"
        class="article-card custom-article-card"
        shadow="hover"
      >
        <div class="custom-card-header">
          <h3>📝 {{ custom.title }}</h3>
          <el-button
            class="btn-delete"
            type="danger"
            link
            @click="deleteCustomArticle(custom.id)"
          >
            删除
          </el-button>
        </div>
        <p class="article-preview">{{ custom.content.slice(0, 100) }}...</p>
        <div class="article-meta">
          <el-tag type="info">我的文章</el-tag>
          <el-tag :type="getDifficultyTag(custom.difficulty)">
            {{ getDifficultyLabel(custom.difficulty) }}
          </el-tag>
          <span>{{ custom.lang === 'cn' ? '中文' : '英文' }}</span>
          <span>{{ custom.char_count }}字</span>
          <span class="article-date">{{ formatDate(custom.createdAt) }}</span>
        </div>
        <el-button type="primary" class="btn-start" @click="startTypingFromCustom(custom)">开始练习</el-button>
      </el-card>

      <!-- 服务器文章列表 -->
      <el-card v-for="article in articles" :key="article.id" class="article-card" shadow="hover">
        <h3>{{ article.title }}</h3>
        <p class="article-preview">{{ article.content.slice(0, 100) }}...</p>
        <div class="article-meta">
          <el-tag :type="getDifficultyTag(article.difficulty)">
            {{ getDifficultyLabel(article.difficulty) }}
          </el-tag>
          <span>{{ article.lang === 'cn' ? '中文' : '英文' }}</span>
          <span>{{ article.char_count }}字</span>
        </div>
        <el-button type="primary" class="btn-start" @click="startTyping(article)">开始练习</el-button>
      </el-card>
    </div>

    <el-pagination
      class="pagination"
      @current-change="handlePageChange"
      :current-page="currentPage"
      :total="total"
      :page-size="10"
      layout="prev, pager, next"
    />

    <!-- 自定义文章弹窗 -->
    <el-dialog
      v-model="showCustomModal"
      title="新建自定义文章"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form :model="customForm" label-width="80px">
        <el-form-item label="标题">
          <el-input v-model="customForm.title" placeholder="请输入文章标题" maxlength="30" show-word-limit />
        </el-form-item>
        <el-form-item label="语言">
          <el-radio-group v-model="customForm.lang">
            <el-radio value="cn">中文</el-radio>
            <el-radio value="en">英文</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="难度">
          <el-select v-model="customForm.difficulty" placeholder="选择难度">
            <el-option label="简单" value="easy" />
            <el-option label="中等" value="medium" />
            <el-option label="困难" value="hard" />
          </el-select>
        </el-form-item>
        <el-form-item label="内容">
          <el-input
            v-model="customForm.content"
            type="textarea"
            :rows="8"
            placeholder="请输入文章内容..."
            maxlength="5000"
            show-word-limit
          />
        </el-form-item>
        <div v-if="customForm.content" class="char-count-info">
          共 {{ getCharCount(customForm.content, customForm.lang) }} 字
        </div>
      </el-form>
      <template #footer>
        <el-button @click="closeCustomModal">取消</el-button>
        <el-button type="success" @click="saveAndStartCustom">保存并练习</el-button>
        <el-button type="primary" @click="startCustomOnly">直接练习</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '@/api'
import { ElMessage ,ElMessageBox} from 'element-plus';
import { useLocalStorage, useToast, formatRelativeTime } from '@/composables/storage/useStorage'
import { sanitizeTitle, sanitizeContent, countValidChars } from '@/utils/sanitize'

const router = useRouter()
const STORAGE_KEY = 'typing_custom_articles'

// 使用composables
const storage = useLocalStorage(STORAGE_KEY)
const { toast, showToast, cleanup: cleanupToast } = useToast()

// 状态
const articles = ref([])
const currentPage = ref(1)
const total = ref(1)
const showCustomModal = ref(false)
const savedCustomArticles = ref([])

const filters = reactive({
  lang: '',
  difficulty: '',
  search: ''
})

const customForm = reactive({
  title: '',
  content: '',
  lang: 'cn',
  difficulty: 'medium'
})

/**
 * 难度标签映射
 */
const getDifficultyLabel = (difficulty) => {
  const labels = {
    easy: '简单',
    medium: '中等',
    hard: '困难'
  }
  return labels[difficulty] || '未知'
}

/**
 * 难度标签颜色映射
 */
const getDifficultyTag = (difficulty) => {
  const tags = {
    easy: 'success',
    medium: 'warning',
    hard: 'danger'
  }
  return tags[difficulty] || 'info'
}

/**
 * 加载服务器文章列表
 */
const loadArticles = async () => {
  try {
    const params = {
      page: currentPage.value,
      page_size: 10
    }
    if (filters.lang) params.lang = filters.lang
    if (filters.difficulty) params.difficulty = filters.difficulty
    
    const result = await api.articles.list(params)
    articles.value = result.items
    total.value = result.total
  } catch (error) {
    console.error('加载文章失败')
    showToast('加载文章失败', 'error')
  }
}

/**
 * 分页切换
 */
const handlePageChange = (page) => {
  currentPage.value = page
  loadArticles()
}

/**
 * 加载本地保存的自定义文章
 */
const loadSavedCustoms = () => {
  savedCustomArticles.value = storage.getAll()
}

/**
 * 打开新建文章弹窗
 */
const openCustomModal = () => {
  customForm.title = ''
  customForm.content = ''
  customForm.lang = 'cn'
  customForm.difficulty = 'medium'
  showCustomModal.value = true
}

/**
 * 关闭新建文章弹窗
 */
const closeCustomModal = () => {
  showCustomModal.value = false
}

/**
 * 计算文章字符数（使用安全过滤工具）
 * 中文按字符数（不含空白），英文按单词数
 */
const getCharCount = (content, lang) => {
  return countValidChars(content, lang)
}

/**
 * 显示过滤警告信息
 */
const showFilterWarnings = (warnings) => {
  if (warnings && warnings.length > 0) {
    setTimeout(() => {
      showToast('已自动清理内容中的不安全元素', 'info')
    }, 500)
  }
}

/**
 * 验证并过滤自定义文章表单
 * @returns {Object|null} 验证通过返回过滤后的数据，失败返回null
 */
const validateAndSanitizeForm = () => {
  // 过滤标题
  const titleResult = sanitizeTitle(customForm.title)
  if (!titleResult.success) {
    showToast(titleResult.error || '标题无效', 'error')
    return null
  }

  // 过滤内容
  const contentResult = sanitizeContent(
    customForm.content,
    customForm.lang,
    5000,
    10
  )
  if (!contentResult.success) {
    showToast(contentResult.error || '内容无效', 'error')
    return null
  }

  // 显示过滤警告
  showFilterWarnings([...titleResult.warnings, ...contentResult.warnings])

  return {
    title: titleResult.text,
    content: contentResult.text,
    lang: customForm.lang,
    difficulty: customForm.difficulty,
    char_count: contentResult.validCount
  }
}

/**
 * 保存自定义文章并开始练习
 */
const saveAndStartCustom = () => {
  const sanitized = validateAndSanitizeForm()
  if (!sanitized) return

  const customItem = {
    id: storage.generateId(),
    ...sanitized,
    createdAt: Date.now()
  }

  if (storage.save(customItem)) {
    loadSavedCustoms()
    showToast('文章已保存', 'success')
    startTyping(customItem)
    closeCustomModal()
  } else {
    showToast('保存失败，可能是存储空间不足', 'error')
  }
}

/**
 * 直接开始练习（不保存）
 */
const startCustomOnly = () => {
  // 标题可以为空，使用默认标题
  const titleResult = sanitizeTitle(customForm.title || '临时练习')
  if (!titleResult.success) {
    showToast(titleResult.error || '标题无效', 'error')
    return
  }

  const contentResult = sanitizeContent(
    customForm.content,
    customForm.lang,
    5000,
    10
  )
  if (!contentResult.success) {
    showToast(contentResult.error || '内容无效', 'error')
    return null
  }

  showFilterWarnings([...titleResult.warnings, ...contentResult.warnings])

  const articleData = {
    id: 'temp_' + Date.now(),
    title: titleResult.text || '临时练习',
    content: contentResult.text,
    lang: customForm.lang,
    difficulty: customForm.difficulty,
    char_count: contentResult.validCount
  }

  startTyping(articleData)
  closeCustomModal()
}

/**
 * 从已保存的自定义文章开始练习
 */
const startTypingFromCustom = (custom) => {
  startTyping(custom)
}

/**
 * 删除自定义文章
 */
const deleteCustomArticle = (id) => {
  if (ElMessageBox.confirm('确定要删除这篇文章吗？', '删除确认', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })) {
    if (storage.remove(id)) {
      loadSavedCustoms()
      ElMessage.success('已删除')
    } else {
      ElMessage.error('删除失败')
    }
  }
}

/**
 * 开始打字练习
 */
const startTyping = (article) => {
  sessionStorage.setItem('selected_article', JSON.stringify(article))
  router.push('/typing')
}

/**
 * 格式化日期为相对时间
 */
const formatDate = formatRelativeTime

onMounted(() => {
  loadArticles()
  loadSavedCustoms()
})

onUnmounted(() => {
  cleanupToast()
})
</script>

<style scoped>
.articles-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
}

/* ===== Toast 提示 ===== */
.toast {
  position: fixed;
  top: 20px;
  left: 50%;
  transform: translateX(-50%);
  padding: 10px 20px;
  border-radius: 8px;
  font-size: 0.875rem;
  font-weight: 500;
  z-index: 10000;
  animation: toastIn 0.2s ease;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.toast.success {
  background-color: #ECFDF5;
  color: #059669;
  border: 1px solid #10B981;
}

.toast.error {
  background-color: #FEF2F2;
  color: #DC2626;
  border: 1px solid #EF4444;
}

.toast.info {
  background-color: #EFF6FF;
  color: #2563EB;
  border: 1px solid #3B82F6;
}

@keyframes toastIn {
  from {
    opacity: 0;
    transform: translateX(-50%) translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateX(-50%) translateY(0);
  }
}

.filters {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
  flex-wrap: wrap;
}

.filter-select {
  width: 140px;
}

.filter-input {
  width: 220px;
}

.article-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.article-card {
  background-color: #FFFFFF;
  border-radius: 12px;
  border: 1px solid #E5E7EB;
  transition: all 0.2s ease;
}

.article-card:hover {
  border-color: #3B82F6;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.1);
}

.article-card h3 {
  margin-bottom: 12px;
  color: #111827;
  font-size: 1rem;
  font-weight: 600;
}

.custom-card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}

.custom-card-header h3 {
  flex: 1;
  margin-bottom: 0;
  word-break: break-all;
}

.custom-article-card {
  border-left: 4px solid #3B82F6;
}

.btn-delete {
  padding: 4px 0;
}

.article-preview {
  color: #6B7280;
  font-size: 0.875rem;
  line-height: 1.6;
  margin-bottom: 16px;
}

.article-meta {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
  font-size: 0.8125rem;
  align-items: center;
  flex-wrap: wrap;
  color: #6B7280;
}

.article-date {
  color: #9CA3AF;
  font-size: 0.75rem;
  margin-left: auto;
}

.btn-start {
  width: 100%;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 32px;
}

.char-count-info {
  text-align: right;
  color: #9CA3AF;
  font-size: 0.8125rem;
  margin-top: -12px;
  margin-bottom: 10px;
}

/* 响应式 */
@media (max-width: 900px) {
  .article-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 600px) {
  .article-grid {
    grid-template-columns: 1fr;
  }
  
  .filters {
    flex-direction: column;
  }
  
  .filter-select,
  .filter-input {
    width: 100%;
  }
}
</style>
