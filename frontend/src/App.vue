<template>
  <div class="common-layout">
    <el-container class="app-layout">
      <!-- 侧边栏 -->
      <el-aside class="app-aside">
        <nav-bar />
      </el-aside>

      <!-- 主内容区域 -->
      <el-container class="app-main">
        <el-main class="main-content">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import NavBar from '@/layouts/NavBar.vue'
</script>

<style>
/* 全局基础样式 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  overflow: hidden;
  background-color: #F9FAFB;
  color: #111827;
}

html, body {
  scrollbar-width: thin;
  scrollbar-color: #D1D5DB #F3F4F6;
}

html::-webkit-scrollbar,
body::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

html::-webkit-scrollbar-track,
body::-webkit-scrollbar-track {
  background: #F3F4F6;
  border-radius: 3px;
}

html::-webkit-scrollbar-thumb,
body::-webkit-scrollbar-thumb {
  background: #D1D5DB;
  border-radius: 3px;
}

html::-webkit-scrollbar-thumb:hover {
  background: #9CA3AF;
}
</style>

<style scoped>
/* 布局容器 */
.common-layout {
  width: 100vw;
  height: 100vh;
  overflow: hidden;
}

.app-layout {
  width: 100%;
  height: 100%;
}

/* 侧边栏 */
.app-aside {
  width: auto;
  height: 100vh;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

/* 主内容区域 */
.app-main {
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
}

.main-content {
  flex: 1;
  padding: 24px 32px;
  overflow-y: auto;
  background-color: #F9FAFB;
}

/* 页脚 */
.footer {
  text-align: center;
  padding: 16px 20px;
  background-color: #FFFFFF;
  color: #6B7280;
  font-size: 0.875rem;
  border-top: 1px solid #E5E7EB;
}
</style>
