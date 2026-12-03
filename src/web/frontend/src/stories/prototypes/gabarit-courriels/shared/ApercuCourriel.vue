<script setup lang="ts">
import type { CourrielId } from '../data/courriels'
import { computed, ref } from 'vue'
import CspSegmentedControl from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'
import CspSwitch from '@/components/base/CspSwitch/CspSwitch.vue'
import { ADRESSE_EXPEDITION, COURRIELS } from '../data/courriels'
import { courrielHtml, courrielTexte } from './gabarit'

const props = defineProps<{ entetes: { titre: string, html: string }[] }>()

const choix = ref<CourrielId>('organisme')
const ecran = ref<'ordinateur' | 'telephone'>('ordinateur')
const sombre = ref(false)
const sansImages = ref(false)
const texteBrut = ref(false)
const sansNom = ref(false)
const role = ref(0)
const design = ref(false)

const optionsCourriel = COURRIELS.map(c => ({ value: c.id, label: c.libelle }))
const optionsEcran = [
  { value: 'ordinateur' as const, label: 'Ordinateur' },
  { value: 'telephone' as const, label: 'Téléphone' },
]

const brut = computed(() => COURRIELS.find(c => c.id === choix.value)!)
const optionsRole = computed(() => brut.value.roles?.map((r, i) => ({ value: String(i), label: r.libelle })) ?? [])
const roleChoisi = computed({
  get: () => String(role.value),
  set: (v: string) => {
    role.value = Number(v)
  },
})
const courriel = computed(() => {
  const variante = brut.value.roles?.[role.value]
  return variante ? { ...brut.value, avant: variante.avant } : brut.value
})
const nom = computed(() => sansNom.value ? '' : courriel.value.destinataire)
const texte = computed(() => courrielTexte(courriel.value, nom.value, design.value))

const apercus = computed(() => props.entetes.map(({ titre, html }) => {
  let source = courrielHtml(courriel.value, html, nom.value, design.value)
  // L'aperçu force le thème choisi, quel que soit celui du poste.
  source = source.replaceAll('@media (prefers-color-scheme: dark)', sombre.value ? '@media all' : '@media not all')
  if (sansImages.value) {
    source = source.replace(/(<img[^>]*?) src="[^"]*"/g, '$1')
  }
  return { titre, source }
}))
</script>

<template>
  <div class="apercu">
    <div class="apercu__reglages">
      <CspSegmentedControl
        v-model="choix"
        legend="Courriel"
        size="sm"
        :options="optionsCourriel"
      />
      <CspSegmentedControl
        v-if="optionsRole.length"
        v-model="roleChoisi"
        legend="Rôle"
        size="sm"
        :options="optionsRole"
      />
      <CspSegmentedControl
        v-model="ecran"
        legend="Écran"
        size="sm"
        :options="optionsEcran"
      />
      <CspSwitch
        v-model="design"
        label="Mode design"
      />
      <CspSwitch
        v-model="sombre"
        label="Mode sombre"
      />
      <CspSwitch
        v-model="sansImages"
        label="Images désactivées"
      />
      <CspSwitch
        v-model="texteBrut"
        label="Texte brut"
      />
      <CspSwitch
        v-model="sansNom"
        label="Nom manquant"
      />
    </div>

    <dl class="apercu__boite">
      <dt>De</dt>
      <dd>{{ courriel.expediteur }} &lt;{{ ADRESSE_EXPEDITION }}&gt;</dd>
      <dt>Objet</dt>
      <dd><strong>{{ courriel.objet }}</strong></dd>
      <dt>Aperçu</dt>
      <dd>{{ courriel.apercu }}</dd>
    </dl>

    <pre
      v-if="texteBrut"
      class="apercu__texte"
    >{{ texte }}</pre>
    <div
      v-else
      class="apercu__cadres"
    >
      <section
        v-for="apercu in apercus"
        :key="apercu.titre"
      >
        <h2 class="apercu__titre">
          {{ apercu.titre }}
        </h2>
        <iframe
          class="apercu__cadre"
          :class="`apercu__cadre--${ecran}`"
          :title="`Courriel, variante ${apercu.titre}`"
          :srcdoc="apercu.source"
          sandbox="allow-same-origin"
        />
      </section>
    </div>
  </div>
</template>

<style scoped lang="scss">
.apercu {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  padding: 1.5rem;
  color: var(--text-default-grey);
}

.apercu__reglages {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  gap: 1rem 1.5rem;
}

.apercu__boite {
  display: grid;
  grid-template-columns: max-content 1fr;
  gap: 0.25rem 1rem;
  margin: 0;

  dt {
    color: var(--text-mention-grey);
  }

  dd {
    margin: 0;
  }
}

.apercu__texte {
  max-width: 40rem;
  margin: 0;
  padding: 1rem;
  border: 1px solid var(--border-default-grey);
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.apercu__cadres {
  display: flex;
  flex-wrap: wrap;
  gap: 1.5rem;
}

.apercu__titre {
  margin: 0 0 0.5rem;
  font-size: 1rem;
  font-weight: 700;
}

.apercu__cadre {
  display: block;
  border: 1px solid var(--border-default-grey);
}

.apercu__cadre--ordinateur {
  width: 680px;
  height: 720px;
}

.apercu__cadre--telephone {
  width: 375px;
  height: 667px;
}
</style>
