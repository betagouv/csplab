<template>
  <div class="story-sidebar-page">
    <aside class="story-sidebar-page__sidebar">
      <slot name="sidebar" />
    </aside>
    <div class="story-sidebar-page__content">
      <slot />
    </div>
  </div>
</template>

<style scoped lang="scss">
.story-sidebar-page {
  display: flex;
  min-height: 100vh;
}

.story-sidebar-page__sidebar {
  flex-shrink: 0;
  border-right: 1px solid var(--border-default-grey);
}

.story-sidebar-page__content {
  flex: 1;
  min-width: 0;
}
</style>
