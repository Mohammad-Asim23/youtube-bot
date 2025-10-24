<template>
  <div class="bg-white rounded-lg shadow-lg flex flex-col h-[calc(100vh-12rem)]">
    <!-- Chat Header with Video & Session Selector -->
    <div class="p-6 border-b border-gray-200">
      <div class="flex items-center justify-between mb-3">
        <h2 class="text-xl font-bold text-gray-900 flex items-center">
          <MessageSquare class="w-5 h-5 mr-2 text-blue-600" />
          Ask Questions
        </h2>
        <button
          v-if="selectedVideo"
          @click="createNewSession"
          class="px-3 py-1.5 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center"
        >
          <Plus class="w-4 h-4 mr-1" />
          New Chat
        </button>
      </div>
      
      <!-- Video Selector -->
      <div v-if="videos.length > 0" class="mb-3">
        <select
          v-model="selectedVideo"
          @change="onVideoChange"
          class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none text-sm"
        >
          <option :value="null">Select a video to chat about...</option>
          <option v-for="video in videos" :key="video.video_id" :value="video.video_id">
            {{ video.title }}
          </option>
        </select>
      </div>

      <!-- Session Selector -->
      <div v-if="selectedVideo && sessions.length > 0" class="flex items-center space-x-2 overflow-x-auto pb-2">
        <button
          v-for="session in sessions"
          :key="session.session_id"
          @click="loadSession(session.session_id)"
          :class="[
            'px-3 py-1.5 text-xs rounded-lg whitespace-nowrap transition-colors flex items-center space-x-1',
            currentSessionId === session.session_id
              ? 'bg-blue-600 text-white'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          ]"
        >
          <span>{{ session.title || 'Untitled Chat' }}</span>
          <span class="text-xs opacity-75">({{ session.message_count }})</span>
          <button
            v-if="currentSessionId === session.session_id"
            @click.stop="deleteCurrentSession"
            class="ml-1 hover:bg-red-500 rounded p-0.5"
          >
            <X class="w-3 h-3" />
          </button>
        </button>
      </div>
    </div>

    <!-- Messages Area -->
    <div ref="messagesContainer" class="flex-1 overflow-y-auto p-6 space-y-4">
      <!-- Welcome Message -->
      <div v-if="messages.length === 0" class="text-center py-12">
        <div class="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <Sparkles class="w-8 h-8 text-blue-600" />
        </div>
        <h3 class="text-lg font-semibold text-gray-900 mb-2">
          Start a Conversation
        </h3>
        <p class="text-gray-500 text-sm max-w-md mx-auto">
          Ask questions about your YouTube videos. I'll provide accurate answers with citations and timestamps.
        </p>
        
        <!-- Example Questions -->
        <div class="mt-6 space-y-2">
          <p class="text-xs font-semibold text-gray-700 uppercase tracking-wide">Try asking:</p>
          <div class="flex flex-wrap gap-2 justify-center">
            <button
              v-for="example in exampleQuestions"
              :key="example"
              @click="question = example"
              class="px-3 py-1 text-xs bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-full transition-colors"
            >
              {{ example }}
            </button>
          </div>
        </div>
      </div>

      <!-- Messages -->
      <div v-for="(message, index) in messages" :key="index">
        <!-- User Message -->
        <div v-if="message.type === 'user'" class="flex justify-end">
          <div class="max-w-3xl bg-blue-600 text-white rounded-lg px-4 py-3">
            <p class="text-sm">{{ message.content }}</p>
          </div>
        </div>

        <!-- Assistant Message -->
        <div v-else class="flex justify-start">
          <div class="max-w-3xl bg-gray-100 rounded-lg px-4 py-3">
            <div class="flex items-start space-x-2 mb-2">
              <Bot class="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
              <div class="flex-1">
                <p class="text-sm text-gray-900 whitespace-pre-wrap">{{ message.content }}</p>
                
                <!-- Citations -->
                <div v-if="message.citations && message.citations.length > 0" class="mt-4 space-y-2">
                  <p class="text-xs font-semibold text-gray-700 uppercase tracking-wide flex items-center">
                    <Link class="w-3 h-3 mr-1" />
                    Sources & Citations
                  </p>
                  <div class="space-y-2">
                    <div
                      v-for="(citation, idx) in message.citations"
                      :key="idx"
                      class="bg-white border border-gray-200 rounded-lg p-3 hover:border-blue-300 transition-colors"
                    >
                      <div class="flex items-start justify-between">
                        <p class="text-xs text-gray-600 flex-1">{{ citation.text }}</p>
                        <a
                          :href="citation.video_url"
                          target="_blank"
                          class="ml-2 flex items-center space-x-1 text-blue-600 hover:text-blue-700 text-xs font-medium flex-shrink-0"
                        >
                          <Clock class="w-3 h-3" />
                          <span>{{ citation.formatted_time }}</span>
                          <ExternalLink class="w-3 h-3" />
                        </a>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- Metadata -->
                <div v-if="message.metadata" class="mt-3 flex items-center space-x-3 text-xs text-gray-500">
                  <span class="flex items-center">
                    <Database class="w-3 h-3 mr-1" />
                    {{ message.metadata.sources_used }} source(s)
                  </span>
                  <span class="flex items-center">
                    <Zap class="w-3 h-3 mr-1" />
                    {{ message.metadata.processing_time.toFixed(2) }}s
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Loading Indicator -->
      <div v-if="loading" class="flex justify-start">
        <div class="bg-gray-100 rounded-lg px-4 py-3">
          <div class="flex items-center space-x-2">
            <Loader class="w-5 h-5 text-blue-600 animate-spin" />
            <span class="text-sm text-gray-600">Thinking...</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Input Area -->
    <div class="p-6 border-t border-gray-200">
      <form @submit.prevent="sendMessage" class="flex space-x-2">
        <input
          v-model="question"
          type="text"
          placeholder="Ask a question about your videos..."
          class="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none"
          :disabled="loading || !selectedVideo"
        />
        <button
          type="submit"
          :disabled="loading || !question.trim() || !selectedVideo"
          class="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors flex items-center"
        >
          <Send v-if="!loading" class="w-5 h-5" />
          <Loader v-else class="w-5 h-5 animate-spin" />
        </button>
      </form>
      <p v-if="!selectedVideo" class="text-xs text-gray-500 mt-2">
        Select a video to start asking questions
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, watch } from 'vue'
import { 
  MessageSquare, Send, Bot, Sparkles, Loader, Link, Clock, 
  ExternalLink, Database, Zap, Plus, X
} from 'lucide-vue-next'
import { apiService } from '../services/api'

const props = defineProps({
  videos: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['chat-sent'])

const question = ref('')
const messages = ref([])
const loading = ref(false)
const messagesContainer = ref(null)
const selectedVideo = ref(null)
const currentSessionId = ref(null)
const sessions = ref([])

const exampleQuestions = [
  "What is the main topic?",
  "Summarize the key points",
  "What are the conclusions?"
]

const sendMessage = async () => {
  if (!question.value.trim() || loading.value || !selectedVideo.value) return

  // Create session if doesn't exist
  if (!currentSessionId.value) {
    await createNewSession()
  }

  const userQuestion = question.value.trim()
  
  // Add user message
  messages.value.push({
    type: 'user',
    content: userQuestion
  })

  question.value = ''
  loading.value = true

  try {
    const response = await apiService.chat(
      userQuestion,
      [selectedVideo.value],
      currentSessionId.value
    )
    
    // Add assistant message
    messages.value.push({
      type: 'assistant',
      content: response.answer,
      citations: response.citations,
      metadata: {
        sources_used: response.sources_used,
        processing_time: response.processing_time
      }
    })

    emit('chat-sent')
    
    // Refresh sessions list
    await loadSessions()
  } catch (error) {
    messages.value.push({
      type: 'assistant',
      content: `Error: ${error.response?.data?.detail || 'Failed to get response'}`,
      citations: [],
      metadata: null
    })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

const onVideoChange = async () => {
  messages.value = []
  currentSessionId.value = null
  sessions.value = []
  
  if (selectedVideo.value) {
    await loadSessions()
    // Auto-load the most recent session if available
    if (sessions.value.length > 0) {
      await loadSession(sessions.value[0].session_id)
    }
  }
}

const loadSessions = async () => {
  if (!selectedVideo.value) return
  
  try {
    const response = await apiService.listSessions(selectedVideo.value)
    sessions.value = response.sessions || []
  } catch (error) {
    console.error('Failed to load sessions:', error)
  }
}

const createNewSession = async () => {
  if (!selectedVideo.value) return
  
  try {
    const session = await apiService.createSession(selectedVideo.value)
    currentSessionId.value = session.session_id
    messages.value = []
    await loadSessions()
  } catch (error) {
    console.error('Failed to create session:', error)
  }
}

const loadSession = async (sessionId) => {
  if (!selectedVideo.value) return
  
  try {
    console.log('Loading session:', sessionId, 'for video:', selectedVideo.value)
    const session = await apiService.getSession(selectedVideo.value, sessionId)
    console.log('Session loaded:', session)
    currentSessionId.value = session.session_id
    
    // Convert session messages to display format
    messages.value = session.messages.map(msg => ({
      type: msg.role === 'user' ? 'user' : 'assistant',
      content: msg.content,
      citations: msg.citations || [],
      metadata: msg.role === 'assistant' ? {
        sources_used: msg.citations?.length || 0,
        processing_time: 0
      } : null
    }))
    
    console.log('Messages loaded:', messages.value.length)
    scrollToBottom()
  } catch (error) {
    console.error('Failed to load session:', error)
  }
}

const deleteCurrentSession = async () => {
  if (!selectedVideo.value || !currentSessionId.value) return
  
  if (!confirm('Delete this chat session?')) return
  
  try {
    await apiService.deleteSession(selectedVideo.value, currentSessionId.value)
    messages.value = []
    currentSessionId.value = null
    await loadSessions()
  } catch (error) {
    console.error('Failed to delete session:', error)
  }
}

const scrollToBottom = async () => {
  await nextTick()
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

// Auto-scroll when new messages arrive
watch(() => messages.value.length, () => {
  scrollToBottom()
})
</script>
