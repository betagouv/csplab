<script setup lang="ts">
import ApercuCourriel from '../../shared/ApercuCourriel.vue'
import { enteteInstitutionnelle } from './entete'
</script>

<template>
  <ApercuCourriel :entetes="[{ titre: 'Institutionnelle', html: enteteInstitutionnelle }]" />
</template>
