<template>
  <el-drawer
    v-model="drawerVisible"
    title="AI 设置"
    direction="rtl"
    size="450px"
    :before-close="handleClose"
  >
    <div class="settings-content">
      <!-- 提供商选择 -->
      <div class="setting-section">
        <h3 class="section-title">
          <el-icon><Cpu /></el-icon>
          AI 提供商
        </h3>

        <el-form-item label="服务提供商">
          <el-select
            v-model="settings.provider"
            placeholder="请选择服务提供商"
            @change="handleProviderChange"
          >
            <el-option label="DeepSeek (云端)" value="deepseek" />
            <el-option label="Ollama (本地)" value="ollama" />
          </el-select>
        </el-form-item>

        <!-- DeepSeek 设置 -->
        <div v-if="settings.provider === 'deepseek'" class="provider-settings">
          <el-form-item label="API Key">
            <el-input
              v-model="settings.api_key"
              type="password"
              placeholder="请输入 DeepSeek API Key"
              show-password
            />
            <span class="form-tip">API Key 可以在 DeepSeek 控制台获取</span>
          </el-form-item>
        </div>

        <!-- 通用设置 -->
        <el-form-item label="Base URL">
          <el-input
            v-model="settings.base_url"
            placeholder="留空使用默认值"
          />
          <span class="form-tip">
            {{ settings.provider === 'deepseek' ? '默认: https://api.deepseek.com/v1/chat/completions' : '默认: http://localhost:11434/api/chat' }}
          </span>
        </el-form-item>

        <el-form-item label="模型名称">
          <el-input
            v-model="settings.model"
            placeholder="留空使用默认值"
          />
          <span class="form-tip">
            {{ settings.provider === 'deepseek' ? '推荐: deepseek-chat' : '推荐: qwen2:0.5b' }}
          </span>
        </el-form-item>
      </div>

      <!-- 连接测试 -->
      <div class="setting-section">
        <h3 class="section-title">
          <el-icon><Link /></el-icon>
          连接测试
        </h3>

        <div class="test-section">
          <el-button
            type="primary"
            :loading="testing"
            @click="testConnection"
          >
            <el-icon v-if="!testing"><Connection /></el-icon>
            {{ testing ? '测试中...' : '测试连接' }}
          </el-button>

          <div v-if="testResult" class="test-result" :class="testResult.status">
            <el-icon v-if="testResult.status === 'success'">
              <CircleCheckFilled />
            </el-icon>
            <el-icon v-else>
              <CircleCloseFilled />
            </el-icon>
            <span>{{ testResult.message }}</span>
          </div>
        </div>
      </div>

      <!-- 操作按钮 -->
      <div class="action-section">
        <el-button type="primary" @click="saveSettings">
          <el-icon><Document /></el-icon>
          保存设置
        </el-button>
        <el-button @click="resetSettings">
          <el-icon><Refresh /></el-icon>
          恢复默认
        </el-button>
      </div>

      <!-- 缓存管理 -->
      <div class="setting-section cache-section">
        <h3 class="section-title">
          <el-icon><Delete /></el-icon>
          缓存管理
        </h3>

        <p class="cache-desc">
          清除本地存储的自定义练习数据，包括自定义文章和拼音练习记录。AI 设置将保留。
        </p>

        <el-popconfirm
          title="确定要清除自定义缓存吗？"
          confirm-button-text="确定"
          cancel-button-text="取消"
          @confirm="handleClearCache"
        >
          <template #reference>
            <el-button type="danger">
              <el-icon><Delete /></el-icon>
              清除自定义缓存
            </el-button>
          </template>
        </el-popconfirm>
      </div>

      <!-- Ollama 使用说明 -->
      <div v-if="settings.provider === 'ollama'" class="setting-section ollama-guide">
        <h3 class="section-title">
          <el-icon><InfoFilled /></el-icon>
          Ollama 使用指南
        </h3>

        <div class="guide-content">
          <h4>安装步骤</h4>
          <ol>
            <li>下载并安装 Ollama：<a href="https://ollama.com/download" target="_blank">官网下载</a></li>
            <li>打开终端，运行：<code>ollama run qwen2:0.5b</code></li>
            <li>等待模型下载完成后，即可使用</li>
          </ol>

          <h4>支持的模型</h4>
          <ul>
            <li><code>qwen2:0.5b</code> - 轻量级中文模型（推荐）</li>
            <li><code>qwen2:1.5b</code> - 中等规模模型</li>
            <li><code>llama3.2:1b</code> - Meta Llama 3.2 模型</li>
            <li><code>gemma2:2b</code> - Google Gemma 2 模型</li>
          </ul>

          <h4>注意事项</h4>
          <ul>
            <li>本地模型首次运行需要下载，可能需要几分钟</li>
            <li>建议配置至少 8GB 内存</li>
            <li>模型文件默认存储在用户目录下</li>
          </ul>
        </div>
      </div>
    </div>
  </el-drawer>
</template>

<script setup>
import { ref, reactive, watch } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Cpu,
  Link,
  Connection,
  CircleCheckFilled,
  CircleCloseFilled,
  Document,
  Refresh,
  InfoFilled,
  Delete
} from '@element-plus/icons-vue'
import { api } from '@/api'

const STORAGE_KEY = 'aiSettings'

// Props
const props = defineProps({
  visible: {
    type: Boolean,
    default: false
  }
})

// Emits
const emit = defineEmits(['update:visible'])

// 状态
const drawerVisible = ref(props.visible)
const settings = ref({
  provider: 'deepseek',
  api_key: '',
  base_url: '',
  model: ''
})
const testing = ref(false)
const testResult = ref(null)

// 监听 props 变化
watch(() => props.visible, (val) => {
  drawerVisible.value = val
  if (val) {
    loadSettings()
  }
})

// 监听抽屉关闭
watch(drawerVisible, (val) => {
  emit('update:visible', val)
})

/**
 * 加载设置
 */
const loadSettings = () => {
  try {
    const stored = localStorage.getItem(STORAGE_KEY)
    if (stored) {
      const saved = JSON.parse(stored)
      settings.value = { ...settings.value, ...saved }
    }
  } catch (error) {
    console.error('加载设置失败:', error)
  }
}

/**
 * 保存设置
 */
const saveSettings = () => {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(settings.value))
    ElMessage.success('设置已保存')
  } catch (error) {
    console.error('保存设置失败:', error)
    ElMessage.error('保存失败')
  }
}

/**
 * 重置设置
 */
const resetSettings = () => {
  settings.value = {
    provider: 'deepseek',
    api_key: '',
    base_url: '',
    model: ''
  }
  testResult.value = null
  saveSettings()
  ElMessage.info('已恢复默认设置')
}

/**
 * 切换提供商
 */
const handleProviderChange = () => {
  testResult.value = null
}

/**
 * 清除自定义缓存数据
 */
const handleClearCache = () => {
  try {
    const keysToRemove = [
      'pinyin_custom_exercises',
      'typing_custom_articles'
    ]
    
    keysToRemove.forEach(key => {
      localStorage.removeItem(key)
    })
    
    ElMessage.success('缓存已清除')
  } catch (error) {
    console.error('清除缓存失败:', error)
    ElMessage.error('清除缓存失败')
  }
}

/**
 * 测试连接
 */
const testConnection = async () => {
  testing.value = true
  testResult.value = null

  try {
    const aiConfig = {
      provider: settings.value.provider,
      api_key: settings.value.api_key || undefined,
      base_url: settings.value.base_url || undefined,
      model: settings.value.model || undefined
    }

    const result = await api.ai.testConnection({ ai_config: aiConfig })
    testResult.value = result

    if (result.status === 'success') {
      ElMessage.success('连接成功！')
    } else {
      ElMessage.error('连接失败')
    }
  } catch (error) {
    console.error('测试连接失败:', error)
    testResult.value = {
      status: 'error',
      message: error.response?.data?.detail || '连接失败，请检查网络或配置'
    }
    ElMessage.error('连接测试失败')
  } finally {
    testing.value = false
  }
}

/**
 * 关闭抽屉
 * @param {Function} done - el-drawer 的 done 回调
 */
const handleClose = (done) => {
  if (done) {
    done()
  }
  drawerVisible.value = false
}

// 初始化加载
loadSettings()
</script>

<style scoped>
.settings-content {
  padding: 0 8px;
}

.setting-section {
  margin-bottom: 32px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
  color: #111827;
  margin: 0 0 20px 0;
  padding-bottom: 12px;
  border-bottom: 1px solid #E5E7EB;
}

.provider-settings {
  border-top: 1px dashed #E5E7EB;
  padding-top: 16px;
  margin-top: 8px;
}

.form-tip {
  display: block;
  font-size: 12px;
  color: #9CA3AF;
  margin-top: 8px;
  line-height: 1.5;
}

.test-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.test-result {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  border-radius: 8px;
  font-size: 14px;
}

.test-result.success {
  background-color: #F0FDF4;
  color: #059669;
}

.test-result.error {
  background-color: #FEF2F2;
  color: #DC2626;
}

.action-section {
  display: flex;
  gap: 12px;
  padding-top: 16px;
  border-top: 1px solid #E5E7EB;
}

.cache-section {
  border-top: 1px solid #E5E7EB;
  padding-top: 24px;
}

.cache-desc {
  color: #6B7280;
  font-size: 14px;
  margin: 0 0 16px 0;
  line-height: 1.6;
}

.ollama-guide {
  background-color: #F9FAFB;
  padding: 20px;
  border-radius: 12px;
}

.guide-content {
  color: #374151;
  line-height: 1.8;
}

.guide-content h4 {
  font-size: 14px;
  font-weight: 600;
  color: #111827;
  margin: 16px 0 12px 0;
}

.guide-content h4:first-child {
  margin-top: 0;
}

.guide-content ol,
.guide-content ul {
  margin: 0 0 16px 20px;
  padding: 0;
}

.guide-content li {
  margin-bottom: 8px;
  font-size: 13px;
}

.guide-content code {
  background-color: #E5E7EB;
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 12px;
}

.guide-content a {
  color: #3B82F6;
  text-decoration: none;
}

.guide-content a:hover {
  text-decoration: underline;
}
</style>
