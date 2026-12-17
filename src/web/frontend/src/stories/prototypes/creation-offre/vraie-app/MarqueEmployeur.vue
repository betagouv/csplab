<script setup lang="ts">
import { computed, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import Compteur from '../variants/mvp/Compteur.vue'
import EditeurTexte from '../variants/mvp/EditeurTexte.vue'
import { db, LIMITES, sauvegarder } from '../variants/mvp/store'

// Onglet « Marque employeur » des Paramètres de l'organisme (Alice, 10/12/2026) : le superviseur rédige une fois la
// présentation de l'organisme ; elle est reprise, sans modification possible, dans l'étape « L'organisme » de chaque
// offre (ordre « en entonnoir », story 2 bis).
const max = LIMITES.descriptifEmployeur
const texte = ref(db.organisme.presentation ?? '')
const lien = ref(db.organisme.pageEmployeur ?? '')
const modifie = computed(() => texte.value !== (db.organisme.presentation ?? '') || lien.value !== (db.organisme.pageEmployeur ?? ''))
const enregistre = ref(false)
function enregistrer() {
  db.organisme.presentation = texte.value.trim()
  texte.value = db.organisme.presentation
  db.organisme.pageEmployeur = lien.value.trim()
  lien.value = db.organisme.pageEmployeur
  sauvegarder()
  enregistre.value = true
}
</script>

<template>
  <section class="marque">
    <div class="marque__tete">
      <h2 class="marque__titre">
        Présentation de l'organisme
      </h2>
      <p class="marque__aide">
        Reprise en tête de toutes les offres d'emploi de {{ db.organisme.nom }}. Les agents qui rédigent une offre la
        voient, sans pouvoir la modifier.
      </p>
    </div>
    <div>
      <p class="marque__label">
        Texte de présentation
      </p>
      <p class="marque__aide">
        Ses missions, sa taille, ce qui le distingue, ce qu'il offre à ses agents
      </p>
      <EditeurTexte
        v-model="texte"
        class="marque__editeur"
        label="Texte de présentation"
        :rows="8"
        @update:model-value="enregistre = false"
      />
      <Compteur
        :texte="texte"
        :max="max"
      />
    </div>
    <CspInput
      v-model="lien"
      class="marque__lien"
      label="Lien vers la page employeur"
      hint="Adresse complète, par exemple https://www.choisirleservicepublic.gouv.fr/employeur/…"
      type="url"
      @update:model-value="enregistre = false"
    />
    <div class="marque__actions">
      <CspButton
        label="Enregistrer"
        :disabled="!modifie"
        @click="enregistrer"
      />
      <span
        v-if="enregistre && !modifie"
        class="marque__ok"
        role="status"
      >Présentation enregistrée.</span>
    </div>
  </section>
</template>

<style scoped lang="scss">
.marque {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  max-width: 48rem;
}

.marque__titre {
  margin: 0;
  font-size: 1.25rem;
}

.marque__aide {
  margin: var(--csp-space-1) 0 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.marque__lien {
  max-width: 32rem;
}

.marque__label {
  margin: 0;
  font-weight: 700;
  font-size: var(--csp-font-size-sm);
}

.marque__editeur {
  margin-top: var(--csp-space-2);
}

.marque__actions {
  display: flex;
  align-items: center;
  gap: var(--csp-space-3);
}

.marque__ok {
  font-size: var(--csp-font-size-sm);
  color: var(--text-default-success);
}
</style>
