<template>
  <div class="dashboard-header">
    <div class="header-content">
      <div class="header-left">
        <h1 class="page-title">
          <el-icon class="title-icon"><DataAnalysis /></el-icon>
          AI 教练中心
        </h1>
        <p class="page-subtitle">全方位提升你的打字能力</p>
      </div>

      <div class="header-right">
        <div class="user-info" v-if="userNickname">
          <el-avatar :size="36" :icon="UserFilled" />
          <span class="nickname">{{ userNickname }}</span>
        </div>

        <el-button
          class="settings-btn"
          circle
          @click="$emit('open-settings')"
        >
          <el-icon><Setting /></el-icon>
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { UserFilled } from '@element-plus/icons-vue'
import { DataAnalysis, Setting } from '@element-plus/icons-vue'

defineEmits(['open-settings'])

const userNickname = ref('')

onMounted(() => {
  // 从 localStorage 获取用户昵称
  try {
    const userData = localStorage.getItem('userData')
    if (userData) {
      const user = JSON.parse(userData)
      userNickname.value = user.nickname || user.username || '用户'
    } else {
      userNickname.value = '打字爱好者'
    }
  } catch {
    userNickname.value = '打字爱好者'
  }
})
</script>

<style scoped>
.dashboard-header {
  background: linear-gradient(135deg, #3B82F6 0%, #8B5CF6 50%, #EC4899 100%);
  border-radius: 20px;
  padding: 32px;
  margin-bottom: 24px;
  box-shadow: 0 10px 30px rgba(59, 130, 246, 0.3);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  flex: 1;
}

.page-title {
  margin: 0 0 8px 0;
  font-size: 28px;
  font-weight: 700;
  color: #FFFFFF;
  display: flex;
  align-items: center;
  gap: 12px;
}

.title-icon {
  font-size: 32px;
}

.page-subtitle {
  margin: 0;
  font-size: 16px;
  color: rgba(255, 255, 255, 0.85);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
  background: rgba(255, 255, 255, 0.2);
  padding: 8px 16px;
  border-radius: 24px;
  backdrop-filter: blur(8px);
}

.nickname {
  color: #FFFFFF;
  font-weight: 500;
  font-size: 14px;
}

.settings-btn {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: #FFFFFF;
  font-size: 18px;
  backdrop-filter: blur(8px);
  transition: all 0.2s;
}

.settings-btn:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: rotate(30deg);
}

@media (max-width: 768px) {
  .dashboard-header {
    padding: 24px 20px;
  }

  .header-content {
    flex-direction: column;
    gap: 20px;
    text-align: center;
  }

  .header-right {
    width: 100%;
    justify-content: center;
  }

  .page-title {
    font-size: 22px;
    justify-content: center;
  }
}
</style>
