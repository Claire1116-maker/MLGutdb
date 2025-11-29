<template>
  <div class="home">
    <Header />
    <BannerSearch />
    <DataStats />
    <Resources />

  </div>
</template>

<script>
import Header from '@/components/Header.vue'
import BannerSearch from '@/components/BannerSearch.vue'
import DataStats from '@/components/DataStats.vue'
import Resources from '@/components/Resources.vue'

export default {
  name: 'Home',
  components: {
    Header,
    BannerSearch,
    DataStats,
    Resources
  }
}
</script>