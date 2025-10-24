<template>
  <div class="bg-white rounded-lg shadow-lg p-6">
    <h2 class="text-xl font-bold text-gray-900 mb-4 flex items-center">
      <Video class="w-5 h-5 mr-2 text-blue-600" />
      Video Library
    </h2>

    <!-- Add Video Form -->
    <div class="mb-6">
      <label class="block text-sm font-medium text-gray-700 mb-2">
        Add YouTube Video
      </label>
      <div class="flex space-x-2">
        <input
          v-model="videoUrl"
          type="text"
          placeholder="Paste YouTube URL or video ID"
          class="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none"
          @keyup.enter="addVideo"
        />
        <button
          @click="addVideo"
          :disabled="loading || !videoUrl"
          class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors flex items-center"
        >
          <Plus v-if="!loading" class="w-5 h-5" />
          <Loader v-else class="w-5 h-5 animate-spin" />
        </button>
      </div>
      
      <!-- Error Message -->
      <p v-if="error" class="mt-2 text-sm text-red-600 flex items-center">
        <AlertCircle class="w-4 h-4 mr-1" />
        {{ error }}
      </p>
      
      <!-- Success Message -->
      <p v-if="success" class="mt-2 text-sm text-green-600 flex items-center">
        <CheckCircle class="w-4 h-4 mr-1" />
        {{ success }}
      </p>
    </div>

    <!-- Video List -->
    <div class="space-y-3">
      <h3 class="text-sm font-semibold text-gray-700 uppercase tracking-wide">
        Indexed Videos ({{ videos.length }})
      </h3>
      
      <div v-if="videos.length === 0" class="text-center py-8 text-gray-500">
        <FileVideo class="w-12 h-12 mx-auto mb-2 opacity-50" />
        <p class="text-sm">No videos indexed yet</p>
        <p class="text-xs mt-1">Add a YouTube video to get started</p>
      </div>

      <div v-else class="space-y-2 max-h-96 overflow-y-auto">
        <div
          v-for="video in videos"
          :key="video.video_id"
          class="p-3 border border-gray-200 rounded-lg hover:border-blue-300 hover:shadow-sm transition-all cursor-pointer"
          @click="selectVideo(video)"
        >
          <div class="flex items-start space-x-3">
            <img
              v-if="video.thumbnail_url"
              :src="video.thumbnail_url"
              :alt="video.title"
              class="w-20 h-14 object-cover rounded"
            />
            <div class="flex-1 min-w-0">
              <h4 class="text-sm font-medium text-gray-900 truncate">
                {{ video.title }}
              </h4>
              <p class="text-xs text-gray-500 mt-1">
                {{ video.channel_title }}
              </p>
              <div class="flex items-center space-x-2 mt-1">
                <span class="text-xs text-gray-400 flex items-center">
                  <Eye class="w-3 h-3 mr-1" />
                  {{ formatNumber(video.view_count) }}
                </span>
                <span class="text-xs text-gray-400 flex items-center">
                  <ThumbsUp class="w-3 h-3 mr-1" />
                  {{ formatNumber(video.like_count) }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Video, Plus, Loader, AlertCircle, CheckCircle, FileVideo, Eye, ThumbsUp } from 'lucide-vue-next'
import { apiService } from '../services/api'

const props = defineProps({
  videos: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['video-added'])

const videoUrl = ref('')
const loading = ref(false)
const error = ref('')
const success = ref('')

const addVideo = async () => {
  if (!videoUrl.value) return

  loading.value = true
  error.value = ''
  success.value = ''

  try {
    const response = await apiService.addVideo(videoUrl.value)
    success.value = response.message
    videoUrl.value = ''
    emit('video-added')
    
    // Clear success message after 3 seconds
    setTimeout(() => {
      success.value = ''
    }, 3000)
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to add video'
  } finally {
    loading.value = false
  }
}

const selectVideo = (video) => {
  // Could emit event to filter chat by this video
  console.log('Selected video:', video)
}

const formatNumber = (num) => {
  if (!num) return '0'
  if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M'
  if (num >= 1000) return (num / 1000).toFixed(1) + 'K'
  return num.toString()
}
</script>
