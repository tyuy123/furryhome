<template>
  <div class="pets-page">
    <div class="page-header">
      <h1 class="page-title">🐾 宠物瞬间</h1>
      <p class="page-subtitle">发现可爱的毛孩子</p>
    </div>
    
    <div class="pets-content">
      <div v-if="loading" class="loading-container">
        <div class="loading-spinner"></div>
        <span>{{ t('common.loading') }}</span>
      </div>
      
      <div v-else-if="pets.length === 0" class="empty-container">
        <div class="empty-icon">🐱</div>
        <p class="empty-text">{{ t('pet.noPet') }}</p>
      </div>
      
      <div v-else class="pets-grid">
        <PetCard 
          v-for="pet in pets" 
          :key="pet.id" 
          :pet="pet" 
          @view-detail="handleViewDetail"
        />
      </div>
      
      <div v-if="hasMore" class="load-more">
        <button 
          class="btn btn-secondary" 
          @click="loadMore"
          :disabled="loadingMore"
        >
          <span v-if="loadingMore">{{ t('common.loading') }}</span>
          <span v-else>{{ t('common.loading') }}...</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import PetCard from '@/components/PetCard.vue'
import { getPets } from '@/api/pet'
import type { Pet } from '@/types'

const router = useRouter()
const { t } = useI18n()

const pets = ref<Pet[]>([])
const loading = ref(true)
const loadingMore = ref(false)
const skip = ref(0)
const limit = ref(12)
const total = ref(0)

const hasMore = computed(() => skip.value < total.value)

const fetchPets = async (isLoadMore = false) => {
  if (isLoadMore) {
    loadingMore.value = true
  } else {
    loading.value = true
  }
  
  try {
    const data = await getPets({
      skip: isLoadMore ? skip.value : 0,
      limit: limit.value,
      sort_by: 'heat'
    })
    
    const petList = (data as unknown as Pet[]) || []
    
    if (isLoadMore) {
      pets.value = [...pets.value, ...petList]
    } else {
      pets.value = petList
    }
    
    skip.value += petList.length
    
  } catch (error) {
    console.error('Failed to fetch pets:', error)
    pets.value = []
  } finally {
    loading.value = false
    loadingMore.value = false
  }
}

const loadMore = () => {
  fetchPets(true)
}

const handleViewDetail = (petId: number) => {
  router.push(`/pets/${petId}`)
}

onMounted(() => {
  fetchPets()
})
</script>

<style scoped>
.pets-page {
  padding: 40px;
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-title {
  font-size: 2.5rem;
  font-weight: bold;
  color: #5c3a21;
  margin: 0 0 10px 0;
}

.page-subtitle {
  font-size: 1.1rem;
  color: #8b7355;
  margin: 0;
}

.loading-container,
.empty-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  color: #999;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f0f0f0;
  border-top-color: #add8e6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 20px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.empty-icon {
  font-size: 5rem;
  margin-bottom: 20px;
}

.empty-text {
  font-size: 1.2rem;
}

.pets-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 30px;
}

.btn {
  padding: 12px 30px;
  font-size: 1.1rem;
  font-weight: bold;
  border: none;
  border-radius: 25px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-secondary {
  background-color: #ffdab9;
  color: #5c3a21;
}

.btn-secondary:hover:not(:disabled) {
  background-color: #ffcba4;
  transform: translateY(-2px);
}

.btn-secondary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.load-more {
  display: flex;
  justify-content: center;
  margin-top: 40px;
}

@media (max-width: 1200px) {
  .pets-grid {
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  }
}

@media (max-width: 768px) {
  .pets-page {
    padding: 20px;
  }
  
  .page-title {
    font-size: 2rem;
  }
  
  .pets-grid {
    grid-template-columns: 1fr;
    gap: 20px;
  }
}
</style>
