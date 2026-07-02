<template>
  <div class="sidebar-container" :class="{ 'is-collapsed': isCollapsed }">
    <!-- 侧边栏收缩/展开按钮 -->
    <div class="sidebar-toggle" @click="toggleSidebar">
      <el-icon :size="20">
        <Fold v-if="!isCollapsed" />
        <Expand v-else />
      </el-icon>
    </div>

    <!-- Logo 区域 -->
    <div class="sidebar-logo">
      <router-link to="/">
        <span class="logo-text">{{ isCollapsed ? '智练' : '智练打字' }}</span>
      </router-link>
    </div>

    <!-- 导航菜单 -->
    <el-menu
      :default-active="activeMenu"
      class="sidebar-menu"
      :collapse="isCollapsed"
      :collapse-transition="false"
      router
    >
      <el-menu-item index="/">
        <el-icon><HomeFilled /></el-icon>
        <template #title>首页</template>
      </el-menu-item>

      <el-menu-item index="/typing">
        <el-icon><Document /></el-icon>
        <template #title>打字测试</template>
      </el-menu-item>

      <el-sub-menu index="/keyboard">
        <template #title>
          <el-icon><EditPen /></el-icon>
          <span>键位练习</span>
        </template>
        <el-menu-item index="/keyboard/basic">
          <el-icon><EditPen /></el-icon>
          <span>基础键位</span>
        </el-menu-item>
        <el-menu-item index="/keyboard/finger">
          <el-icon><EditPen /></el-icon>
          <span>指法练习</span>
        </el-menu-item>
        <el-menu-item index="/keyboard/pinyin">
          <el-icon><EditPen /></el-icon>
          <span>拼音练习</span>
        </el-menu-item>
        <el-menu-item index="/keyboard/wubi">
          <el-icon><EditPen /></el-icon>
          <span>听声打字</span>
        </el-menu-item>
      </el-sub-menu>

      <el-menu-item index="/competition">
        <el-icon><Trophy /></el-icon>
        <template #title>竞赛模式</template>
      </el-menu-item>

      <el-menu-item index="/rankings">
        <el-icon><Rank /></el-icon>
        <template #title>排行榜</template>
      </el-menu-item>

      <el-menu-item index="/articles">
        <el-icon><Reading /></el-icon>
        <template #title>文章库</template>
      </el-menu-item>

      <el-menu-item index="/ai-lab">
        <el-icon><Cpu /></el-icon>
        <template #title>AI教练中心</template>
      </el-menu-item>
    </el-menu>

    
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import {
  HomeFilled,
  Document,
  EditPen,
  Trophy,
  Rank,
  Reading,
  Cpu,
  Fold,
  Expand,
  Setting
} from '@element-plus/icons-vue'

const route = useRoute()

// 侧边栏折叠状态
const isCollapsed = ref(false)

// 当前激活的菜单
const activeMenu = computed(() => route.path)

// 切换侧边栏折叠状态
const toggleSidebar = () => {
  isCollapsed.value = !isCollapsed.value
}
</script>

<style scoped>
/* 侧边栏容器 */
.sidebar-container {
  display: flex;
  flex-direction: column;
  width: 220px;
  height: 100vh;
  background-color: #FFFFFF;
  transition: width 0.3s ease;
  position: relative;
  overflow: hidden;
  border-right: 1px solid #E5E7EB;
}

/* 折叠状态 */
.sidebar-container.is-collapsed {
  width: 64px;
}

/* 收缩/展开按钮 */
.sidebar-toggle {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 48px;
  color: #6B7280;
  cursor: pointer;
  transition: background-color 0.2s;
}

.sidebar-toggle:hover {
  background-color: #F3F4F6;
}

/* Logo 区域 */
.sidebar-logo {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 80px;
  border-bottom: 1px solid #F3F4F6;
}

.sidebar-logo a {
  text-decoration: none;
}

.logo-text {
  font-size: 1.25rem;
  font-weight: 700;
  color: #111827;
  white-space: nowrap;
  overflow: hidden;
}

/* 菜单样式 */
.sidebar-menu {
  flex: 1;
  border-right: none;
  background: transparent;
  overflow-y: auto;
  overflow-x: hidden;
}

.sidebar-menu:not(.el-menu--collapse) {
  width: 220px;
}

:deep(.el-menu-item) {
  color: #6B7280;
  height: 48px;
  line-height: 48px;
}

:deep(.el-menu-item:hover) {
  background-color: #F3F4F6;
  color: #111827;
}

:deep(.el-menu-item.is-active) {
  background-color: #EFF6FF;
  color: #3B82F6;
  font-weight: 500;
}

:deep(.el-menu-item.is-active::before) {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 3px;
  height: 20px;
  background-color: #3B82F6;
  border-radius: 0 2px 2px 0;
}

:deep(.el-menu-item .el-icon) {
  color: inherit;
}

/* 子菜单样式 */
:deep(.el-sub-menu__title) {
  color: #6B7280;
  height: 48px;
  line-height: 48px;
  padding-left: 20px !important;
}

:deep(.el-sub-menu__title:hover) {
  background-color: #F3F4F6;
  color: #111827;
}

/* 子菜单展开列表背景设为白色 */
:deep(.el-menu--inline) {
  background-color: #FFFFFF !important;
}

/* 子菜单箭头图标颜色 */
:deep(.el-sub-menu__icon-arrow) {
  color: #9CA3AF;
}

/* 子菜单项样式 */
:deep(.el-sub-menu .el-menu-item) {
  height: 44px;
  line-height: 44px;
  padding-left: 48px !important;
  color: #6B7280;
  background-color: transparent;
}

:deep(.el-sub-menu .el-menu-item:hover) {
  background-color: #F3F4F6;
  color: #111827;
}

:deep(.el-sub-menu .el-menu-item.is-active) {
  background-color: #EFF6FF;
  color: #3B82F6;
  font-weight: 500;
}

</style>
