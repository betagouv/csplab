<script setup lang="ts">
import type { PartieOffre } from './etapes'
import type { Offre } from './store'
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import ChampsDemande from './ChampsDemande.vue'
import { useDemande } from './demande'
import ListeCorrections from './ListeCorrections.vue'
import { useNav } from './nav'
import SuiviDemande from './SuiviDemande.vue'

const props = defineProps<{ offre: Offre }>()
const emit = defineEmits<{ aller: [partie: PartieOffre, label: string] }>()
const open = defineModel<boolean>('open', { default: false })
const { aller: allerEcran } = useNav()
const o = computed(() => props.offre)
const { aDemander, aCorriger, complet, libelleEnvoi, etatEnvoi, envoyer } = useDemande(o)

let pendingTarget: { partie: PartieOffre, label: string } | null = null
function aller(partie: PartieOffre, label: string) {
  pendingTarget = { partie, label }
  open.value = false
}
function handleCloseAutoFocus(event: Event) {
  if (!pendingTarget) {
    return
  }
  event.preventDefault()
  const target = pendingTarget
  pendingTarget = null
  emit('aller', target.partie, target.label)
}
function envoyerEtSuivre() {
  envoyer()
  open.value = false
  allerEcran({ nom: 'offre', id: o.value.id, section: 'autorisation' })
}
</script>

<template>
  <CspDrawer
    :open="open"
    title="Demande d'autorisation"
    description="Les services ci-dessous examinent ces informations avant la publication. Le reste de l'annonce peut être complété avant ou après la demande."
    size="md"
    @update:open="(v: boolean) => (open = v)"
    @close-auto-focus="handleCloseAutoFocus"
  >
    <div class="tiroir">
      <CspCallout
        v-if="aDemander && o.correction"
        :variant="aCorriger.length ? 'warning' : 'success'"
        :title="`Correction demandée par ${o.correction.par} (${o.correction.nom})`"
      >
        <ListeCorrections
          :offre="o"
          @aller="aller"
        />
      </CspCallout>
      <ChampsDemande
        :offre="o"
        @aller="aller"
      />
      <div>
        <SuiviDemande :offre="o" />
        <p class="note">
          Les demandes partent en même temps. Les valideurs remplissent ensuite le code poste, le groupe RIFSEEP et le
          cycle de travail. Pendant l'attente, ces informations sont verrouillées ; vous pouvez
          compléter le reste de l'annonce.
        </p>
      </div>
    </div>

    <template
      v-if="aDemander"
      #footer
    >
      <div class="pied">
        <p
          class="pied__texte"
          :class="{ 'pied__texte--ok': complet, 'pied__texte--erreur': aCorriger.length }"
        >
          {{ etatEnvoi }}
        </p>
        <CspButton
          :label="libelleEnvoi"
          icon="ri:send-plane-line"
          is-icon-left
          :disabled="!complet"
          @click="envoyerEtSuivre"
        />
      </div>
    </template>
  </CspDrawer>
</template>

<style scoped lang="scss">
.tiroir {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
}

.note {
  margin: var(--csp-space-3) 0 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.pied {
  display: flex;
  flex: 1;
  flex-direction: column;
  align-items: flex-end;
  gap: var(--csp-space-3);
}

.pied__texte {
  align-self: stretch;
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);

  &--erreur {
    color: var(--text-default-error);
  }

  &--ok {
    color: var(--text-default-success);
  }
}
</style>
