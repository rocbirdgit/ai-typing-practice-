import { ref } from 'vue'

/**
 * localStorage 本地存储管理 composable
 * @param {string} storageKey - localStorage存储键名
 * @returns {Object} 存储操作方法
 */
export function useLocalStorage(storageKey) {
  /**
   * 获取所有存储的数据
   * @returns {Array} 数据列表
   */
  const getAll = () => {
    try {
      const data = localStorage.getItem(storageKey)
      return data ? JSON.parse(data) : []
    } catch (e) {
      console.error('读取本地存储失败:', e)
      return []
    }
  }

  /**
   * 保存新数据项（添加到列表开头）
   * @param {Object} item - 要保存的数据项
   * @returns {boolean} 是否保存成功
   */
  const save = (item) => {
    try {
      const list = getAll()
      list.unshift(item)
      localStorage.setItem(storageKey, JSON.stringify(list))
      return true
    } catch (e) {
      console.error('保存到本地存储失败:', e)
      return false
    }
  }

  /**
   * 删除指定ID的数据项
   * @param {string} id - 数据项ID
   * @returns {boolean} 是否删除成功
   */
  const remove = (id) => {
    try {
      const list = getAll().filter(item => item.id !== id)
      localStorage.setItem(storageKey, JSON.stringify(list))
      return true
    } catch (e) {
      console.error('删除本地存储失败:', e)
      return false
    }
  }

  /**
   * 更新指定ID的数据项
   * @param {string} id - 数据项ID
   * @param {Object} updates - 要更新的字段
   * @returns {boolean} 是否更新成功
   */
  const update = (id, updates) => {
    try {
      const list = getAll()
      const index = list.findIndex(item => item.id === id)
      if (index !== -1) {
        list[index] = { ...list[index], ...updates }
        localStorage.setItem(storageKey, JSON.stringify(list))
        return true
      }
      return false
    } catch (e) {
      console.error('更新本地存储失败:', e)
      return false
    }
  }

  /**
   * 生成唯一ID
   * @returns {string} 唯一标识符
   */
  const generateId = () => {
    return 'item_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9)
  }

  return {
    getAll,
    save,
    remove,
    update,
    generateId
  }
}

/**
 * Toast 消息提示 composable
 * @returns {Object} Toast控制方法和状态
 */
export function useToast() {
  const toast = ref({ show: false, message: '', type: 'success' })
  let toastTimer = null

  /**
   * 显示Toast消息
   * @param {string} message - 提示内容
   * @param {string} type - 类型 success/error/info/warning
   * @param {number} duration - 显示时长(ms)
   */
  const showToast = (message, type = 'success', duration = 2000) => {
    if (toastTimer) clearTimeout(toastTimer)
    toast.value = { show: true, message, type }
    toastTimer = setTimeout(() => {
      toast.value.show = false
    }, duration)
  }

  /**
   * 隐藏Toast消息
   */
  const hideToast = () => {
    if (toastTimer) clearTimeout(toastTimer)
    toast.value.show = false
  }

  /**
   * 清理定时器（组件卸载时调用）
   */
  const cleanup = () => {
    if (toastTimer) clearTimeout(toastTimer)
  }

  return {
    toast,
    showToast,
    hideToast,
    cleanup
  }
}

/**
 * 格式化日期为相对时间
 * @param {number} timestamp - 时间戳
 * @returns {string} 格式化后的时间字符串
 */
export function formatRelativeTime(timestamp) {
  const date = new Date(timestamp)
  const now = new Date()
  const diff = now - date

  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  if (diff < 604800000) return `${Math.floor(diff / 86400000)}天前`

  return `${date.getMonth() + 1}/${date.getDate()}`
}
