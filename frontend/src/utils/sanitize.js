/**
 * 内容安全过滤工具
 * 提供文本内容的安全过滤、清理和验证功能
 */

/**
 * HTML转义映射表
 */
const HTML_ESCAPE_MAP = {
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;',
  '/': '&#x2F;',
  '`': '&#x60;',
  '=': '&#x3D;'
}

/**
 * 危险HTML标签正则（用于检测和移除）
 */
const DANGEROUS_TAGS = /<(script|style|iframe|object|embed|form|input|button|textarea|select|option|link|meta|base|svg|math|img|video|audio|source|track|canvas|noscript|noembed|noframes)[^>]*>.*?<\/\1>|<(script|style|iframe|object|embed|form|input|button|textarea|select|option|link|meta|base|img|video|audio|source|track|canvas|noscript|noembed|noframes)[^>]*\/?>/gi

/**
 * 所有HTML标签正则
 */
const ALL_HTML_TAGS = /<[^>]*>/g

/**
 * 控制字符正则（除了换行、回车、制表符）
 */
const CONTROL_CHARS = /[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/g

/**
 * 不可见特殊字符正则（零宽字符等）
 */
const INVISIBLE_CHARS = /[\u200B-\u200D\uFEFF\u00AD]/g

/**
 * 多个连续空白字符正则（行内空格/制表符）
 */
const MULTIPLE_SPACES = /[ \t]+/g

/**
 * Windows换行符 \r\n
 */
const WINDOWS_NEWLINE = /\r\n/g

/**
 * 旧Mac换行符 \r
 */
const MAC_NEWLINE = /\r/g

/**
 * 行首空白字符
 */
const LINE_START_SPACES = /^[ \t]+/gm

/**
 * 行尾空白字符
 */
const LINE_END_SPACES = /[ \t]+$/gm

/**
 * 连续多个空行正则（2个及以上空行合并为1个）
 */
const MULTIPLE_EMPTY_LINES = /\n{2,}/g

/**
 * 开头空行
 */
const LEADING_EMPTY_LINES = /^\n+/

/**
 * 结尾空行
 */
const TRAILING_EMPTY_LINES = /\n+$/

/**
 * 过滤配置选项
 * @typedef {Object} FilterOptions
 * @property {number} maxLength - 最大长度限制
 * @property {number} minLength - 最小长度限制
 * @property {boolean} removeHtml - 是否移除HTML标签
 * @property {boolean} escapeHtml - 是否转义HTML特殊字符（与removeHtml互斥）
 * @property {boolean} removeControlChars - 是否移除控制字符
 * @property {boolean} removeInvisibleChars - 是否移除不可见字符
 * @property {boolean} normalizeWhitespace - 是否规范化空白字符
 * @property {boolean} removeEmptyLines - 是否移除空行（默认true；false时保留单个空行作为段落分隔）
 * @property {boolean} trim - 是否去除首尾空白
 * @property {string} lang - 语言类型（cn/en）
 */

/**
 * 默认过滤配置
 */
const DEFAULT_OPTIONS = {
  maxLength: 5000,
  minLength: 1,
  removeHtml: true,
  escapeHtml: false,
  removeControlChars: true,
  removeInvisibleChars: true,
  normalizeWhitespace: true,
  removeEmptyLines: true,
  trim: true,
  lang: 'cn'
}

/**
 * 检测内容是否包含潜在危险内容
 * @param {string} text - 要检测的文本
 * @returns {Object} 检测结果 { isSafe, warnings, dangers }
 */
export function detectDangerousContent(text) {
  const warnings = []
  const dangers = []

  if (!text || typeof text !== 'string') {
    return { isSafe: false, warnings: [], dangers: ['内容为空'] }
  }

  // 检测script标签
  if (/<script[^>]*>/i.test(text)) {
    dangers.push('包含script标签')
  }

  // 检测事件处理属性
  if (/\s(on\w+)\s*=/i.test(text)) {
    dangers.push('包含事件处理属性')
  }

  // 检测javascript:协议
  if (/javascript\s*:/i.test(text)) {
    dangers.push('包含javascript协议')
  }

  // 检测data:协议（可能包含恶意内容）
  if (/data\s*:\s*text\/html/i.test(text)) {
    dangers.push('包含data:HTML协议')
  }

  // 检测iframe
  if (/<iframe[^>]*>/i.test(text)) {
    warnings.push('包含iframe标签')
  }

  // 检测HTML注释（可能隐藏恶意代码）
  if (/<!--.*?-->/s.test(text)) {
    warnings.push('包含HTML注释')
  }

  return {
    isSafe: dangers.length === 0,
    warnings,
    dangers
  }
}

/**
 * 转义HTML特殊字符
 * @param {string} text - 要转义的文本
 * @returns {string} 转义后的文本
 */
export function escapeHtml(text) {
  if (!text || typeof text !== 'string') return ''
  return text.replace(/[&<>"'`=\/]/g, char => HTML_ESCAPE_MAP[char] || char)
}

/**
 * 移除所有HTML标签
 * @param {string} text - 要处理的文本
 * @returns {string} 处理后的文本
 */
export function removeHtmlTags(text) {
  if (!text || typeof text !== 'string') return ''
  // 先移除危险标签及内容
  let result = text.replace(DANGEROUS_TAGS, '')
  // 再移除所有其他标签但保留内容
  result = result.replace(ALL_HTML_TAGS, '')
  return result
}

/**
 * 移除控制字符
 * @param {string} text - 要处理的文本
 * @returns {string} 处理后的文本
 */
export function removeControlCharacters(text) {
  if (!text || typeof text !== 'string') return ''
  return text.replace(CONTROL_CHARS, '')
}

/**
 * 移除不可见特殊字符（零宽空格等）
 * @param {string} text - 要处理的文本
 * @returns {string} 处理后的文本
 */
export function removeInvisibleCharacters(text) {
  if (!text || typeof text !== 'string') return ''
  return text.replace(INVISIBLE_CHARS, '')
}

/**
 * 统一换行符为 \n
 * @param {string} text - 要处理的文本
 * @returns {string} 处理后的文本
 */
export function unifyNewlines(text) {
  if (!text || typeof text !== 'string') return ''
  let result = text
  // Windows \r\n -> \n
  result = result.replace(WINDOWS_NEWLINE, '\n')
  // 旧Mac \r -> \n
  result = result.replace(MAC_NEWLINE, '\n')
  return result
}

/**
 * 规范化空白字符
 * - 统一换行符
 * - 移除行首和行尾的空白字符
 * - 合并行内多个空格/制表符为单个空格
 * - 移除空行（可配置保留单个段落分隔空行）
 * @param {string} text - 要处理的文本
 * @param {boolean} removeEmptyLines - 是否完全移除空行（true=移除所有空行，false=保留单个空行作为段落分隔）
 * @returns {string} 处理后的文本
 */
export function normalizeWhitespace(text, removeEmptyLines = true) {
  if (!text || typeof text !== 'string') return ''
  let result = text

  // 1. 统一换行符
  result = unifyNewlines(result)

  // 2. 移除行首空白字符
  result = result.replace(LINE_START_SPACES, '')
  // 3. 移除行尾空白字符
  result = result.replace(LINE_END_SPACES, '')

  // 4. 按行分割处理
  const lines = result.split('\n')

  // 5. 处理每一行：合并行内多个空格/制表符为单个空格
  const processedLines = lines.map(line => {
    return line.replace(MULTIPLE_SPACES, ' ')
  })

  // 6. 移除开头空行
  let startIdx = 0
  while (startIdx < processedLines.length && processedLines[startIdx].trim() === '') {
    startIdx++
  }

  // 7. 移除结尾空行
  let endIdx = processedLines.length - 1
  while (endIdx >= 0 && processedLines[endIdx].trim() === '') {
    endIdx--
  }

  if (startIdx > endIdx) {
    return ''
  }

  const trimmedLines = processedLines.slice(startIdx, endIdx + 1)

  // 8. 处理中间空行
  const resultLines = []
  let previousWasEmpty = false

  for (const line of trimmedLines) {
    const isEmpty = line.trim() === ''

    if (isEmpty) {
      if (!previousWasEmpty && !removeEmptyLines) {
        // 保留单个空行作为段落分隔
        resultLines.push('')
      }
      previousWasEmpty = true
    } else {
      resultLines.push(line)
      previousWasEmpty = false
    }
  }

  return resultLines.join('\n')
}

/**
 * 计算有效字符数
 * @param {string} text - 文本内容
 * @param {string} lang - 语言类型（cn/en）
 * @returns {number} 有效字符数
 */
export function countValidChars(text, lang = 'cn') {
  if (!text || typeof text !== 'string') return 0
  const cleanText = text.trim()
  if (lang === 'cn') {
    // 中文：移除所有空白后计数
    return cleanText.replace(/\s/g, '').length
  } else {
    // 英文：按单词计数
    return cleanText.split(/\s+/).filter(w => w.length > 0).length
  }
}

/**
 * 安全过滤文本内容
 * @param {string} text - 要过滤的文本
 * @param {Partial<FilterOptions>} options - 过滤选项
 * @returns {Object} 过滤结果 { success, text, error, warnings, originalLength, filteredLength }
 */
export function sanitizeText(text, options = {}) {
  const config = { ...DEFAULT_OPTIONS, ...options }
  const warnings = []

  // 验证输入类型
  if (text === null || text === undefined) {
    return {
      success: false,
      text: '',
      error: '内容不能为空',
      warnings: [],
      originalLength: 0,
      filteredLength: 0
    }
  }

  if (typeof text !== 'string') {
    return {
      success: false,
      text: '',
      error: '内容格式不正确',
      warnings: [],
      originalLength: 0,
      filteredLength: 0
    }
  }

  let result = text
  const originalLength = text.length

  // 检测危险内容
  const detection = detectDangerousContent(result)
  warnings.push(...detection.warnings, ...detection.dangers)

  // 移除控制字符
  if (config.removeControlChars) {
    result = removeControlCharacters(result)
  }

  // 移除不可见字符
  if (config.removeInvisibleChars) {
    result = removeInvisibleCharacters(result)
  }

  // 处理HTML
  if (config.removeHtml) {
    result = removeHtmlTags(result)
  } else if (config.escapeHtml) {
    result = escapeHtml(result)
  }

  // 规范化空白字符（包含统一换行符、清理行首尾空白、处理空行）
  if (config.normalizeWhitespace) {
    result = normalizeWhitespace(result, config.removeEmptyLines)
  }

  // 注意：normalizeWhitespace 内部已处理首尾空白，此处仅在未启用 normalizeWhitespace 时执行 trim
  if (config.trim && !config.normalizeWhitespace) {
    result = result.trim()
  }

  // 计算有效字符数
  const validCount = countValidChars(result, config.lang)

  // 长度限制检查
  if (result.length > config.maxLength) {
    warnings.push(`内容超过最大长度限制，已截断至${config.maxLength}字符`)
    result = result.slice(0, config.maxLength)
  }

  // 最小长度检查
  if (validCount < config.minLength) {
    return {
      success: false,
      text: result,
      error: `有效内容不足，至少需要${config.minLength}个有效字符`,
      warnings,
      originalLength,
      filteredLength: result.length,
      validCount
    }
  }

  return {
    success: true,
    text: result,
    error: null,
    warnings,
    originalLength,
    filteredLength: result.length,
    validCount
  }
}

/**
 * 用于文章标题的快速过滤
 * @param {string} title - 标题文本
 * @param {number} maxLength - 最大长度（默认30）
 * @returns {Object} 过滤结果
 */
export function sanitizeTitle(title, maxLength = 30) {
  return sanitizeText(title, {
    maxLength,
    minLength: 1,
    removeHtml: true,
    removeControlChars: true,
    removeInvisibleChars: true,
    normalizeWhitespace: true,
    removeEmptyLines: true,
    trim: true,
    lang: 'cn'
  })
}

/**
 * 用于文章内容的快速过滤
 * 保留单个空行作为段落分隔
 * @param {string} content - 内容文本
 * @param {string} lang - 语言类型
 * @param {number} maxLength - 最大长度（默认5000）
 * @param {number} minValidChars - 最小有效字符数（默认10）
 * @returns {Object} 过滤结果
 */
export function sanitizeContent(content, lang = 'cn', maxLength = 5000, minValidChars = 10) {
  return sanitizeText(content, {
    maxLength,
    minLength: minValidChars,
    removeHtml: true,
    removeControlChars: true,
    removeInvisibleChars: true,
    normalizeWhitespace: true,
    removeEmptyLines: false,
    trim: true,
    lang
  })
}

/**
 * 用于拼音练习文本的快速过滤
 * 移除所有空行，确保文本连续
 * @param {string} text - 练习文本
 * @param {number} maxLength - 最大长度（默认2000）
 * @param {number} minValidChars - 最小有效字符数（默认5）
 * @returns {Object} 过滤结果
 */
export function sanitizePinyinText(text, maxLength = 2000, minValidChars = 5) {
  return sanitizeText(text, {
    maxLength,
    minLength: minValidChars,
    removeHtml: true,
    removeControlChars: true,
    removeInvisibleChars: true,
    normalizeWhitespace: true,
    removeEmptyLines: true,
    trim: true,
    lang: 'cn'
  })
}
