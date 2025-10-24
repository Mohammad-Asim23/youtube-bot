<template>
  <div class="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
    <!-- Header -->
    <header class="bg-white shadow-sm border-b border-gray-200">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-3">
            <div class="w-10 h-10 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-lg flex items-center justify-center">
              <Youtube class="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 class="text-2xl font-bold text-gray-900">YouTube RAG Chatbot</h1>
              <p class="text-sm text-gray-500">AI-powered video understanding</p>
            </div>
          </div>
          <div class="flex items-center space-x-4">
            <div v-if="systemStatus" class="flex items-center space-x-2 text-sm">
              <div class="flex items-center space-x-1">
                <div class="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                <span class="text-gray-600">{{ systemStatus.llm_provider }}</span>
              </div>
              <span class="text-gray-400">|</span>
              <span class="text-gray-600">{{ systemStatus.videos_indexed }} videos</span>
            </div>
          </div>
        </div>
      </div>
    </header>

    <!-- Main Content -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <!-- Left Sidebar - Video Management -->
        <div class="lg:col-span-1">
          <VideoManager 
            @video-added="handleVideoAdded"
            :videos="videos"
          />
        </div>

        <!-- Right Content - Chat Interface -->
        <div class="lg:col-span-2">
          <ChatInterface 
            :videos="videos"
            @chat-sent="handleChatSent"
          />
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Youtube } from 'lucide-vue-next'
import VideoManager from './components/VideoManager.vue'
import ChatInterface from './components/ChatInterface.vue'
import { apiService } from './services/api'

const videos = ref([])
const systemStatus = ref(null)

const loadVideos = async () => {
  try {
    const response = await apiService.listVideos()
    videos.value = response.videos
  } catch (error) {
    console.error('Error loading videos:', error)
  }
}

const loadSystemStatus = async () => {
  try {
    systemStatus.value = await apiService.healthCheck()
  } catch (error) {
    console.error('Error loading system status:', error)
  }
}

const handleVideoAdded = () => {
  loadVideos()
  loadSystemStatus()
}

const handleChatSent = () => {
  // Could add analytics or other side effects here
}

onMounted(() => {
  loadVideos()
  loadSystemStatus()
})
</script>
