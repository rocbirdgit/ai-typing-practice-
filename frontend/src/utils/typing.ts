export interface TextGroup {
  source: string;
  userInput: string;
  completed: boolean;
  errorCount: number;
}

export interface TypingStats {
  totalChars: number;
  correctChars: number;
  errorChars: number;
  charsPerMinute: number;
  accuracy: number;
  progressPercent: number;
  
  backspaceCount: number;
  errorByType: {
    chinese: number;
    english: number;
    number: number;
    punctuation: number;
  };
  firstHalfSpeed: number;
  secondHalfSpeed: number;
  firstTryAccuracy: number;
  frequentErrors: Array<{ char: string; count: number }>;
  avgKeyInterval: number;
}

export const TYPING_CONFIG = {
  TIMER_INTERVAL: 1000,
  RETRY_MAX_ATTEMPTS: 3,
  RETRY_DELAY_MS: 2000,
  DEFAULT_FONT_SIZE: 16,
  DEFAULT_FONT_FAMILY: "'Consolas', 'Monaco', monospace",
  PADDING_HORIZONTAL: 32,
};

/**
 * 字符宽度测量缓存
 * 以 `${char}_${fontSize}_${fontFamily}` 为 key 缓存测量结果
 */
const charWidthCache = new Map<string, number>();

/**
 * Canvas 上下文缓存
 */
let canvasContext: CanvasRenderingContext2D | null = null;

/**
 * 获取或创建 Canvas 上下文用于文本测量
 */
function getCanvasContext(fontSize: number, fontFamily: string): CanvasRenderingContext2D {
  if (!canvasContext) {
    const canvas = document.createElement('canvas');
    canvasContext = canvas.getContext('2d');
  }
  if (canvasContext) {
    canvasContext.font = `${fontSize}px ${fontFamily}`;
  }
  return canvasContext!;
}

/**
 * 测量单个字符的显示宽度
 * @param char - 要测量的字符
 * @param fontSize - 字体大小
 * @param fontFamily - 字体族
 * @returns 字符的显示宽度（像素）
 */
export function measureCharWidth(char: string, fontSize: number, fontFamily: string): number {
  const cacheKey = `${char}_${fontSize}_${fontFamily}`;
  
  if (charWidthCache.has(cacheKey)) {
    return charWidthCache.get(cacheKey)!;
  }
  
  const ctx = getCanvasContext(fontSize, fontFamily);
  const metrics = ctx.measureText(char);
  const width = metrics.width;
  
  charWidthCache.set(cacheKey, width);
  return width;
}

/**
 * 测量字符串的显示宽度
 * @param str - 要测量的字符串
 * @param fontSize - 字体大小
 * @param fontFamily - 字体族
 * @returns 字符串的显示宽度（像素）
 */
export function measureTextWidth(str: string, fontSize: number, fontFamily: string): number {
  if (!str) return 0;
  
  const ctx = getCanvasContext(fontSize, fontFamily);
  const metrics = ctx.measureText(str);
  return metrics.width;
}

/**
 * 判断字符是否为空白字符
 */
function isWhitespace(char: string): boolean {
  return /\s/.test(char);
}

/**
 * 判断字符是否为中文/日文/韩文等全角字符
 */
export function isFullWidthChar(char: string): boolean {
  if (!char) return false;
  const code = char.charCodeAt(0);
  return (
    (code >= 0x4e00 && code <= 0x9fff) ||
    (code >= 0x3040 && code <= 0x30ff) ||
    (code >= 0xac00 && code <= 0xd7af)
  );
}

/**
 * 判断字符是否为标点符号（中英文）
 */
function isPunctuation(char: string): boolean {
  const punctuationRegex = /[.,!?;:'"()（）。，！？；：""''、—…《》【】]/;
  return punctuationRegex.test(char);
}

/**
 * 将文本分割成 tokens（单词或短语）
 * 英文单词保持完整，中文按标点分割成短语
 * @param text - 要分割的文本
 * @returns token 数组
 */
function tokenizeText(text: string): string[] {
  const tokens: string[] = [];
  let currentToken = '';
  let lastCharWasCJK = false;
  
  for (let i = 0; i < text.length; i++) {
    const char = text[i];
    const isCJK = isFullWidthChar(char);
    const isSpace = isWhitespace(char);
    const isPunc = isPunctuation(char);
    
    if (isSpace) {
      if (currentToken) {
        tokens.push(currentToken);
        currentToken = '';
      }
      tokens.push(char);
      lastCharWasCJK = false;
    } else if (isCJK) {
      // CJK 字符：累积到当前 token（不再单独分割）
      if (!lastCharWasCJK && currentToken) {
        tokens.push(currentToken);
        currentToken = '';
      }
      currentToken += char;
      lastCharWasCJK = true;
    } else if (isPunc) {
      // 标点符号：跟随当前 token（中文标点跟随中文，英文标点跟随英文）
      currentToken += char;
      // 如果是中文标点或英文句号、问号、感叹号，结束当前短语
      const isSentenceEnd = /[。！？.?!]/.test(char);
      if (isSentenceEnd || (lastCharWasCJK && isPunc)) {
        tokens.push(currentToken);
        currentToken = '';
      }
      lastCharWasCJK = false;
    } else {
      // 普通字符（英文、数字等）：累积到当前 token
      if (lastCharWasCJK && currentToken) {
        tokens.push(currentToken);
        currentToken = '';
      }
      currentToken += char;
      lastCharWasCJK = false;
    }
  }
  
  if (currentToken) {
    tokens.push(currentToken);
  }
  
  return tokens;
}

/**
 * 基于容器宽度和字体样式智能分割文本
 * @param text - 要分割的文本
 * @param containerWidth - 容器可用宽度（像素）
 * @param fontSize - 字体大小
 * @param fontFamily - 字体族
 * @returns 分组后的 TextGroup 数组
 */
/**
 * 判断是否为短单词（通常不应该单独占一行）
 */
function isShortWord(token: string): boolean {
  // 去除前后空格和标点后的纯单词长度
  const trimmed = token.replace(/^\s+|\s+$|[.,!?;:'"()（）。，！？；：""''、—…《》【】]/g, '');
  return trimmed.length <= 3;
}

export function splitTextIntoGroups(
  text: string,
  containerWidth?: number,
  fontSize: number = TYPING_CONFIG.DEFAULT_FONT_SIZE,
  fontFamily: string = TYPING_CONFIG.DEFAULT_FONT_FAMILY
): TextGroup[] {
  const availableWidth = containerWidth || (fontSize * 60);
  const maxWidth = availableWidth - TYPING_CONFIG.PADDING_HORIZONTAL;
  
  if (maxWidth <= 0) {
    return [{
      source: text,
      userInput: '',
      completed: false,
      errorCount: 0,
    }];
  }
  
  const groups: TextGroup[] = [];
  const lines = text.split('\n');
  
  lines.forEach(line => {
    if (line.length === 0) {
      if (groups.length > 0 && groups[groups.length - 1].source.length > 0) {
        groups.push({
          source: '',
          userInput: '',
          completed: true,
          errorCount: 0,
        });
      }
      return;
    }
    
    const tokens = tokenizeText(line);
    let currentLine = '';
    let currentWidth = 0;
    let pendingShortWord = '';
    let pendingShortWordWidth = 0;
    
    for (const token of tokens) {
      const tokenWidth = measureTextWidth(token, fontSize, fontFamily);
      
      if (isWhitespace(token)) {
        // 空格：如果有待处理的短单词，先处理
        if (pendingShortWord) {
          currentLine += pendingShortWord;
          currentWidth += pendingShortWordWidth;
          pendingShortWord = '';
          pendingShortWordWidth = 0;
        }
        currentLine += token;
        currentWidth += tokenWidth;
        continue;
      }
      
      // 如果当前行不为空，且加上当前 token 会超出宽度
      if (currentWidth > 0 && currentWidth + tokenWidth > maxWidth) {
        // 如果是短单词，尝试把它放到下一行的开头
        if (isShortWord(token)) {
          // 检查是否可以把短单词和下一个token合并到下一行
          pendingShortWord = token;
          pendingShortWordWidth = tokenWidth;
          
          // 结束当前行（不包含短单词）
          groups.push({
            source: currentLine,
            userInput: '',
            completed: false,
            errorCount: 0,
          });
          currentLine = '';
          currentWidth = 0;
          continue;
        }
        
        // 结束当前行
        groups.push({
          source: currentLine,
          userInput: '',
          completed: false,
          errorCount: 0,
        });
        currentLine = '';
        currentWidth = 0;
      }
      
      // 如果有待处理的短单词，先添加
      if (pendingShortWord) {
        currentLine += pendingShortWord;
        currentWidth += pendingShortWordWidth;
        pendingShortWord = '';
        pendingShortWordWidth = 0;
      }
      
      // 如果单个 token 宽度超过最大宽度（超长单词），需要按字符拆分
      if (tokenWidth > maxWidth) {
        if (currentLine) {
          groups.push({
            source: currentLine,
            userInput: '',
            completed: false,
            errorCount: 0,
          });
          currentLine = '';
          currentWidth = 0;
        }
        
        for (const char of token) {
          const charWidth = measureCharWidth(char, fontSize, fontFamily);
          
          if (currentWidth > 0 && currentWidth + charWidth > maxWidth) {
            groups.push({
              source: currentLine,
              userInput: '',
              completed: false,
              errorCount: 0,
            });
            currentLine = char;
            currentWidth = charWidth;
          } else {
            currentLine += char;
            currentWidth += charWidth;
          }
        }
      } else {
        currentLine += token;
        currentWidth += tokenWidth;
      }
    }
    
    // 处理待处理的短单词
    if (pendingShortWord) {
      currentLine += pendingShortWord;
    }
    
    if (currentLine.length > 0) {
      groups.push({
        source: currentLine,
        userInput: '',
        completed: false,
        errorCount: 0,
      });
    }
  });
  
  while (groups.length > 0 && groups[groups.length - 1].source.length === 0) {
    groups.pop();
  }
  
  return groups;
}

/**
 * 格式化时间（秒转为 MM:SS 格式）
 */
export function formatTime(seconds: number): string {
  const validSeconds = isNaN(seconds) || !isFinite(seconds) ? 0 : Math.max(0, seconds);
  const mins = Math.floor(validSeconds / 60);
  const secs = validSeconds % 60;
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
}

/**
 * 判断字符类型
 */
function getCharType(char: string): 'chinese' | 'english' | 'number' | 'punctuation' | 'other' {
  const code = char.charCodeAt(0);
  if (code >= 0x4e00 && code <= 0x9fff) return 'chinese';
  if ((code >= 0x41 && code <= 0x5a) || (code >= 0x61 && code <= 0x7a)) return 'english';
  if (code >= 0x30 && code <= 0x39) return 'number';
  if (/[.,!?;:'"()（）。，！？；：""''、—…《》【】\-\s]/.test(char)) return 'punctuation';
  return 'other';
}

/**
 * 计算打字统计数据
 */
export function calculateStats(
  groups: TextGroup[],
  elapsedTime: number,
  startTime: number | null,
  backspaceCount: number = 0,
  keyTimestamps: number[] = []
): TypingStats {
  const totalChars = groups.reduce((sum, group) => sum + group.source.length, 0);

  let correctChars = 0;
  let errorChars = 0;
  let firstTryCorrect = 0;
  let firstTryTotal = 0;
  
  const errorByType = { chinese: 0, english: 0, number: 0, punctuation: 0 };
  const errorCharMap = new Map<string, number>();

  let allChars: Array<{ source: string; typed: string; correct: boolean }> = [];

  groups.forEach(group => {
    const minLength = Math.min(group.source.length, group.userInput.length);
    for (let i = 0; i < minLength; i++) {
      const sourceChar = group.source[i];
      const typedChar = group.userInput[i];
      const isCorrect = typedChar === sourceChar;
      
      allChars.push({ source: sourceChar, typed: typedChar, correct: isCorrect });
      
      if (isCorrect) {
        correctChars++;
      } else {
        errorChars++;
        const charType = getCharType(sourceChar);
        if (charType !== 'other') {
          errorByType[charType]++;
        }
        errorCharMap.set(sourceChar, (errorCharMap.get(sourceChar) || 0) + 1);
      }
    }
    errorChars += Math.max(0, group.userInput.length - group.source.length);
  });

  for (let i = 0; i < allChars.length; i++) {
    if (i === 0 || allChars[i].typed !== allChars[i - 1].typed) {
      firstTryTotal++;
      if (allChars[i].correct) {
        firstTryCorrect++;
      }
    }
  }

  const minutes = elapsedTime > 0 ? elapsedTime / 60 : 0;
  const charsPerMinute = minutes > 0 ? Math.round(correctChars / minutes) : 0;
  
  const totalTyped = correctChars + errorChars;
  const accuracy = totalTyped > 0 ? Math.round((correctChars / totalTyped) * 100) : 100;
  const firstTryAccuracy = firstTryTotal > 0 ? Math.round((firstTryCorrect / firstTryTotal) * 100) : 100;

  const typed = groups.reduce((sum, group) => sum + group.userInput.length, 0);
  const progressPercent = totalChars > 0 ? Math.round((typed / totalChars) * 100) : 0;

  const halfIndex = Math.floor(allChars.length / 2);
  const firstHalfCorrect = allChars.slice(0, halfIndex).filter(c => c.correct).length;
  const secondHalfCorrect = allChars.slice(halfIndex).filter(c => c.correct).length;
  
  const firstHalfMinutes = minutes > 0 ? minutes / 2 : 0;
  const secondHalfMinutes = minutes > 0 ? minutes / 2 : 0;
  
  const firstHalfSpeed = firstHalfMinutes > 0 ? Math.round(firstHalfCorrect / firstHalfMinutes) : 0;
  const secondHalfSpeed = secondHalfMinutes > 0 ? Math.round(secondHalfCorrect / secondHalfMinutes) : 0;

  const frequentErrors = Array.from(errorCharMap.entries())
    .map(([char, count]) => ({ char, count }))
    .sort((a, b) => b.count - a.count)
    .slice(0, 10);

  let avgKeyInterval = 0;
  if (keyTimestamps.length >= 2) {
    let totalInterval = 0;
    for (let i = 1; i < keyTimestamps.length; i++) {
      totalInterval += keyTimestamps[i] - keyTimestamps[i - 1];
    }
    avgKeyInterval = Math.round(totalInterval / (keyTimestamps.length - 1));
  }

  return {
    totalChars,
    correctChars,
    errorChars,
    charsPerMinute,
    accuracy,
    progressPercent,
    elapsedTime,
    backspaceCount,
    errorByType,
    firstHalfSpeed,
    secondHalfSpeed,
    firstTryAccuracy,
    frequentErrors,
    avgKeyInterval,
  };
}

/**
 * 验证字符是否有效
 */
export function validateChar(char: string): boolean {
  return typeof char === 'string' && char.length === 1;
}

/**
 * 清理输入内容（限制长度）
 */
export function sanitizeInput(input: string, source: string): string {
  return input.slice(0, source.length);
}

/**
 * 判断一行是否完成
 * @description 当用户输入长度达到原文长度时即判定为完成，允许包含错误字符
 *              错误字符会被统计，但不会阻止用户继续练习
 * @param group - 文本分组对象
 * @returns 是否完成该行
 */
export function isLineComplete(group: TextGroup): boolean {
  return group.userInput.length >= group.source.length;
}

/**
 * 获取当前活动分组的索引
 */
export function getCurrentGroupIndex(groups: TextGroup[]): number {
  return groups.findIndex(g => !g.completed);
}

/**
 * 判断分组是否被锁定
 */
export function isGroupLocked(groups: TextGroup[], groupIndex: number): boolean {
  const currentGroupIndex = getCurrentGroupIndex(groups);
  if (currentGroupIndex === -1) {
    return true;
  }
  return groupIndex !== currentGroupIndex;
}

/**
 * 获取字符的样式类名
 */
export function getCharClass(group: TextGroup, charIndex: number): string {
  if (charIndex >= group.userInput.length) {
    return 'char-untyped';
  }

  if (group.userInput[charIndex] === group.source[charIndex]) {
    return group.completed ? 'char-completed' : 'char-correct';
  } else {
    return 'char-error';
  }
}

/**
 * 安全解析 sessionStorage 数据
 */
export function safeParseSessionStorage(key: string): any {
  try {
    const value = sessionStorage.getItem(key);
    if (value) {
      return JSON.parse(value);
    }
    return null;
  } catch {
    sessionStorage.removeItem(key);
    return null;
  }
}

/**
 * 清除字符宽度缓存（当字体样式改变时调用）
 */
export function clearCharWidthCache(): void {
  charWidthCache.clear();
}

/**
 * 获取字符宽度缓存大小（用于调试）
 */
export function getCharWidthCacheSize(): number {
  return charWidthCache.size;
}

export interface TypingSession {
  articleId: number | string | null;
  articleContent: string;
  typedText: string;
  startTime: number | null;
  elapsedTime: number;
  errorCount: number;
  isPaused: boolean;
  backspaceCount: number;
  savedAt: number;
}

const TYPING_SESSION_KEY = 'typing_session';
const SESSION_EXPIRE_MS = 24 * 60 * 60 * 1000;

/**
 * 保存打字会话到 localStorage
 * @param session - 打字会话数据
 */
export function saveTypingSession(session: Omit<TypingSession, 'savedAt'>): void {
  try {
    const sessionData: TypingSession = {
      ...session,
      savedAt: Date.now()
    };
    localStorage.setItem(TYPING_SESSION_KEY, JSON.stringify(sessionData));
  } catch (error) {
    console.error('保存打字会话失败:', error);
  }
}

/**
 * 从 localStorage 恢复打字会话
 * @param articleId - 当前文章 ID（用于匹配）
 * @returns 打字会话数据，如果不存在或过期则返回 null
 */
export function restoreTypingSession(articleId?: number | string | null): TypingSession | null {
  try {
    const stored = localStorage.getItem(TYPING_SESSION_KEY);
    if (!stored) return null;

    const session: TypingSession = JSON.parse(stored);

    if (Date.now() - session.savedAt > SESSION_EXPIRE_MS) {
      localStorage.removeItem(TYPING_SESSION_KEY);
      return null;
    }

    if (articleId !== undefined && articleId !== null) {
      if (session.articleId !== articleId) {
        return null;
      }
    }

    return session;
  } catch (error) {
    console.error('恢复打字会话失败:', error);
    localStorage.removeItem(TYPING_SESSION_KEY);
    return null;
  }
}

/**
 * 清除打字会话缓存
 */
export function clearTypingSession(): void {
  try {
    localStorage.removeItem(TYPING_SESSION_KEY);
  } catch (error) {
    console.error('清除打字会话失败:', error);
  }
}

/**
 * 检查是否存在有效的打字会话
 * @param articleId - 当前文章 ID（可选）
 */
export function hasValidTypingSession(articleId?: number | string | null): boolean {
  const session = restoreTypingSession(articleId);
  return session !== null;
}
