<script setup lang="ts">
import ApercuCourriel from '../../shared/ApercuCourriel.vue'
import { enteteCompacte } from './entete'
</script>

<template>
  <ApercuCourriel :entetes="[{ titre: 'Compacte', html: enteteCompacte }]" />
</template>
