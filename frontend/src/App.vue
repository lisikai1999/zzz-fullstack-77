<template>
  <div class="app">
    <header class="app-header">
      <h1>NLP 句法分析可视化教学工具</h1>
      <nav>
        <router-link to="/grammar">语法编辑器</router-link>
        <router-link to="/cyk">CYK 解析</router-link>
        <router-link to="/dependency">依存分析</router-link>
      </nav>
    </header>
    <main class="app-main">
      <router-view />
    </main>
  </div>
</template>

<script setup lang="ts">
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: #f5f7fa;
  color: #2c3e50;
}

.app-header {
  background: #1a237e;
  color: white;
  padding: 1rem 2rem;
  display: flex;
  align-items: center;
  gap: 2rem;
}

.app-header h1 {
  font-size: 1.3rem;
  white-space: nowrap;
}

.app-header nav {
  display: flex;
  gap: 1rem;
}

.app-header nav a {
  color: rgba(255, 255, 255, 0.8);
  text-decoration: none;
  padding: 0.4rem 1rem;
  border-radius: 4px;
  transition: all 0.2s;
}

.app-header nav a:hover,
.app-header nav a.router-link-active {
  color: white;
  background: rgba(255, 255, 255, 0.15);
}

.app-main {
  padding: 1.5rem 2rem;
  max-width: 1400px;
  margin: 0 auto;
}

.card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.btn {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.2s;
}

.btn-primary {
  background: #1a237e;
  color: white;
}

.btn-primary:hover {
  background: #283593;
}

.btn-success {
  background: #2e7d32;
  color: white;
}

.btn-danger {
  background: #c62828;
  color: white;
}

.btn-secondary {
  background: #546e7a;
  color: white;
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

input, select, textarea {
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 0.9rem;
}

input:focus, select:focus, textarea:focus {
  outline: none;
  border-color: #1a237e;
}
</style>
