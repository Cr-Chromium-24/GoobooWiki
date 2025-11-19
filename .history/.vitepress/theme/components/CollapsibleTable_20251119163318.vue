<!-- .vitepress/theme/components/CollapsibleTable.vue -->
<template>
  <div :class="['collapsible-card', { 'is-active': isOpen }]" :id="id">
    <!-- 标题栏：现在是一个完整的点击区域 -->
    <button
      type="button"
      class="card-header"
      :aria-expanded="isOpen"
      :aria-controls="contentId"
      @click="handleClick"
    >
      <div class="header-left">
        <!-- 装饰性的小图标，类似游戏原本的UI装饰 -->
        <span class="status-dot"></span>
        <span class="title-text">{{ title }}</span>
      </div>

      <div class="header-right">
        <!-- 如果有数据，可以显示简略信息(可选扩展)，这里只放箭头 -->
        <span :class="['chevron', { 'is-open': isOpen }]" aria-hidden="true">
          <i class="fa-solid fa-chevron-right"></i>
        </span>
      </div>
    </button>

    <!-- 内容部分 -->
    <transition name="slide-fade">
      <div
        v-if="isOpen"
        :id="contentId"
        class="card-body"
        role="region"
        :aria-labelledby="id"
      >
        <div class="body-inner">
          <!-- 插槽：放在表格上方（如注释） -->
          <div v-if="$slots.notes" class="notes-section">
            <slot name="notes" />
          </div>

          <!-- 表格组件 -->
          <div class="table-container">
            <DynamicTable :data="data" />
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue';
import DynamicTable from './DynamicTable.vue';

const props = defineProps({
  id: { type: String, required: true },
  title: { type: String, required: true },
  data: { type: Array, required: true },
  activeId: { type: String, default: '' },
});

const emit = defineEmits(['toggle']);

const isOpen = computed(() => props.id === props.activeId);
const contentId = computed(() => `content-${props.id}`);

const handleClick = () => {
  emit('toggle', props.id);
};

// 滚动逻辑保持不变，优化了平滑度
const scrollToTarget = (targetId) => {
  const element = document.getElementById(targetId);
  if (element) {
    // 留出顶部导航栏的高度 + 一些空隙
    const offset = 80;
    const elementPosition = element.getBoundingClientRect().top;
    const offsetPosition = elementPosition + window.pageYOffset - offset;

    window.scrollTo({
      top: offsetPosition,
      behavior: 'smooth' // 使用平滑滚动体验更好
    });
  }
};

onMounted(() => {
  const handleHashChange = () => {
    const targetId = window.location.hash.substring(1);
    if (targetId === props.id) {
      emit('toggle', props.id);
      import('vue').then(({ nextTick }) => {
        nextTick(() => scrollToTarget(props.id));
      });
    }
  };

  document.addEventListener('click', (e) => {
    const link = e.target.closest('a');
    if (link && link.hash && link.closest('.VPDocAsideOutline')) {
      e.preventDefault();
      window.location.hash = link.hash;
    }
  }, { capture: true });

  if (window.location.hash) handleHashChange();
  window.addEventListener('hashchange', handleHashChange);
});
</script>

<style scoped>
/* 卡片容器 */
.collapsible-card {
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
  border-radius: 12px;
  margin-bottom: 1rem;
  overflow: hidden;
  transition: all 0.3s ease;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

/* 激活状态（展开时） */
.collapsible-card.is-active {
  border-color: var(--vp-c-brand);
  background: var(--vp-c-bg); /* 展开时背景变亮/变白 */
  box-shadow: 0 8px 20px rgba(0,0,0,0.1);
}

/* 头部按钮 */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  padding: 1rem 1.5rem;
  background: transparent;
  border: none;
  cursor: pointer;
  transition: background 0.2s;
}

.card-header:hover {
  background-color: var(--vp-c-bg-mute);
}

/* 标题左侧区域 */
.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

/* 状态点（类似游戏任务点） */
.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background-color: var(--vp-c-text-3);
  transition: background-color 0.3s, transform 0.3s;
}

.collapsible-card.is-active .status-dot {
  background-color: var(--vp-c-brand);
  box-shadow: 0 0 8px var(--vp-c-brand);
  transform: scale(1.2);
}

.title-text {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--vp-c-text-1);
}

.collapsible-card.is-active .title-text {
  color: var(--vp-c-brand);
}

/* 箭头动画 */
.chevron {
  color: var(--vp-c-text-3);
  transition: transform 0.3s cubic-bezier(0.25, 0.8, 0.5, 1);
  font-size: 0.9rem;
}

/* 使用 CSS 画一个箭头，如果不使用 FontAwesome */
.chevron::after {
  content: '';
  display: inline-block;
  width: 8px;
  height: 8px;
  border-top: 2px solid currentColor;
  border-right: 2px solid currentColor;
  transform: rotate(45deg); /* 向右 */
  transition: transform 0.3s;
}

.chevron.is-open::after {
  transform: rotate(135deg); /* 向下 */
}

/* 内容区域 */
.card-body {
  border-top: 1px solid var(--vp-c-divider);
  background-color: var(--vp-c-bg-alt); /* 内容区稍微深一点的背景 */
}

.body-inner {
  padding: 1.5rem;
}

/* 注释插槽区域 */
.notes-section {
  margin-bottom: 1.5rem;
}

/* 表格容器：防止表格过宽溢出 */
.table-container {
  width: 100%;
  overflow-x: auto;
  border-radius: 8px;
}

/* 简单的进入动画 */
.slide-fade-enter-active,
.slide-fade-leave-active {
  transition: all 0.3s ease-out;
  max-height: 1000px; /* 这是一个黑魔法，用于 transition height */
  opacity: 1;
}

.slide-fade-enter-from,
.slide-fade-leave-to {
  max-height: 0;
  opacity: 0;
  padding-top: 0;
  padding-bottom: 0;
}
</style>