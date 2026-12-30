<script setup lang="ts">
import { ref } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCard from '@/components/base/CspCard/CspCard.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspSeparator from '@/components/base/CspSeparator/CspSeparator.vue'
import { useMediaQuery } from '@/composables/ui/useMediaQuery'
import { offrePrincipale } from '../../data/candidatMock'
import CandidateHeader from '../../shared/CandidateHeader.vue'
import SectionRepliable from '../../shared/suivi/SectionRepliable.vue'

// `sansEnTete` : la page est affichée sous l'en-tête du site (parcours global du suivi).
// `modeCandidature` (Alice, 21/12/2026) : « Postuler » sur la plateforme, « Postuler » avec un
// picto lien vers un site tiers, ou « Postuler par mail » qui ouvre une modale avec l'adresse.
export type ModeCandidature = 'plateforme' | 'site' | 'mail'

// `dejaPostule` (Alice, 30/12/2026) : après l'envoi, « Postuler » devient « Déjà postulé », désactivé.
withDefaults(defineProps<{ sansEnTete?: boolean, modeCandidature?: ModeCandidature, dejaPostule?: boolean }>(), {
  modeCandidature: 'plateforme',
})

// Fil d'Ariane « Offres › intitulé » (Alice, 19/12/2026) ; « Offres » émet `offres`.
defineEmits<{
  postuler: []
  offres: []
}>()
const ADRESSE_CANDIDATURE = 'recrutement.dinum@example.gouv.fr'
const modaleMail = ref(false)
const copie = ref(false)

async function copierAdresse() {
  await navigator.clipboard?.writeText(ADRESSE_CANDIDATURE).catch(() => {})
  copie.value = true
}

function changerModaleMail(ouverte: boolean) {
  modaleMail.value = ouverte
  copie.value = false
}

const offre = offrePrincipale
// Téléphone, « mobile first » (Alice, 30/12/2026) : pleine largeur sur fond blanc, employeur sur
// une ligne, date limite dans les informations clés, description ouverte puis rubriques en
// accordéons ; le bouton Postuler reste en bas de l'écran.
const ordinateur = useMediaQuery('(width >= 48em)')
</script>

<template>
  <div class="page-offre">
    <CandidateHeader
      v-if="!sansEnTete"
      variant="public"
    />

    <main class="page-offre__main">
      <div class="page-offre__layout">
        <div class="page-offre__content">
          <nav
            class="page-offre__breadcrumb"
            aria-label="Fil d’Ariane"
          >
            <ol>
              <li>
                <button
                  type="button"
                  @click="$emit('offres')"
                >
                  Offres
                </button>
              </li>
              <li aria-hidden="true">
                <CspIcon
                  name="ri:arrow-right-s-line"
                  :size="16"
                />
              </li>
              <li aria-current="page">
                {{ offre.intitule }}
              </li>
            </ol>
          </nav>

          <div class="page-offre__header">
            <CspBadge
              label="Offre ouverte"
              type="success"
              variant="soft"
            />
            <h1 class="page-offre__title">
              {{ offre.intitule }}
            </h1>
            <p
              v-if="!ordinateur"
              class="page-offre__organisme-ligne"
            >
              {{ offre.organisme }}<template v-if="offre.service">
                · {{ offre.service }}
              </template>
            </p>
            <p
              v-else
              class="page-offre__organisme"
            >
              <CspIcon
                name="ri:government-line"
                :size="18"
              />
              {{ offre.organisme }}
              <span
                v-if="offre.service"
                class="page-offre__service"
              >— {{ offre.service }}</span>
            </p>

            <ul class="page-offre__meta">
              <li>
                <CspIcon
                  name="ri:map-pin-line"
                  :size="16"
                />
                {{ offre.localisation }}
              </li>
              <li>
                <CspIcon
                  name="ri:briefcase-line"
                  :size="16"
                />
                {{ offre.typeContrat }}
              </li>
              <li>
                <CspIcon
                  name="ri:money-euro-circle-line"
                  :size="16"
                />
                {{ offre.remunerationDetail }}
              </li>
              <li v-if="!ordinateur">
                <CspIcon
                  name="ri:calendar-line"
                  :size="16"
                />
                Candidatures jusqu'au {{ offre.dateLimiteCandidature }}
              </li>
            </ul>
          </div>

          <section class="page-offre__section">
            <h2>Description du poste</h2>
            <p>{{ offre.description }}</p>
          </section>

          <SectionRepliable
            class="page-offre__section"
            niveau="h2"
            titre="Vos missions"
            :repliable="!ordinateur"
          >
            <ul class="page-offre__list">
              <li
                v-for="mission in offre.missions"
                :key="mission"
              >
                {{ mission }}
              </li>
            </ul>
          </SectionRepliable>

          <SectionRepliable
            class="page-offre__section"
            niveau="h2"
            titre="Profil recherché"
            :repliable="!ordinateur"
          >
            <ul class="page-offre__list">
              <li
                v-for="profil in offre.profilRecherche"
                :key="profil"
              >
                {{ profil }}
              </li>
            </ul>
          </SectionRepliable>

          <SectionRepliable
            class="page-offre__section"
            niveau="h2"
            titre="Informations pratiques"
            :repliable="!ordinateur"
          >
            <dl class="page-offre__infos">
              <div
                v-for="info in offre.informationsPratiques"
                :key="info.label"
                class="page-offre__info"
              >
                <dt>{{ info.label }}</dt>
                <dd>{{ info.valeur }}</dd>
              </div>
            </dl>
          </SectionRepliable>

          <SectionRepliable
            class="page-offre__section"
            niveau="h2"
            titre="Étapes du recrutement"
            :repliable="!ordinateur"
          >
            <ol class="page-offre__etapes">
              <li
                v-for="(etape, index) in offre.etapesProcessus"
                :key="etape"
              >
                <span class="page-offre__etape-numero">{{ index + 1 }}</span>
                {{ etape }}
              </li>
            </ol>
          </SectionRepliable>
        </div>

        <aside
          v-if="ordinateur"
          class="page-offre__sidebar"
        >
          <CspCard class="page-offre__cta-card">
            <template #title>
              Postuler à cette offre
            </template>

            <div class="page-offre__cta-actions">
              <template v-if="modeCandidature === 'plateforme'">
                <CspButton
                  variant="primary"
                  size="lg"
                  :label="dejaPostule ? 'Déjà postulé' : 'Postuler'"
                  :disabled="dejaPostule"
                  class="page-offre__cta-button"
                  @click="$emit('postuler')"
                />

                <p
                  v-if="!dejaPostule"
                  class="page-offre__no-account"
                >
                  La connexion avec FranceConnect est obligatoire pour candidater.
                </p>
              </template>

              <template v-else-if="modeCandidature === 'site'">
                <p class="page-offre__cta-hint">
                  <CspIcon
                    name="ri:information-line"
                    :size="16"
                  />
                  La candidature se fait sur le site du recruteur, dans un nouvel onglet.
                </p>
                <CspButton
                  variant="primary"
                  size="lg"
                  label="Postuler"
                  icon="ri:external-link-line"
                  aria-label="Postuler sur le site du recruteur (nouvel onglet)"
                  class="page-offre__cta-button"
                />
              </template>

              <template v-else>
                <p class="page-offre__cta-hint">
                  <CspIcon
                    name="ri:information-line"
                    :size="16"
                  />
                  Ce recruteur reçoit les candidatures par mail.
                </p>
                <CspButton
                  variant="primary"
                  size="lg"
                  label="Postuler par mail"
                  icon="ri:mail-line"
                  is-icon-left
                  class="page-offre__cta-button"
                  @click="modaleMail = true"
                />
              </template>
            </div>

            <CspSeparator class="page-offre__cta-separator" />

            <dl class="page-offre__cta-infos">
              <div>
                <dt>Référence</dt>
                <dd>{{ offre.reference }}</dd>
              </div>
              <div>
                <dt>Candidatures jusqu'au</dt>
                <dd>{{ offre.dateLimiteCandidature }}</dd>
              </div>
            </dl>
          </CspCard>
        </aside>
      </div>
    </main>

    <!-- Téléphone (retour de Marion, 30/12/2026) : le bouton reste en bas de l'écran, et l'encart
         « Postuler à cette offre » passe sous le contenu de l'offre. -->
    <div class="page-offre__barre">
      <CspButton
        v-if="modeCandidature === 'plateforme'"
        variant="primary"
        size="lg"
        :label="dejaPostule ? 'Déjà postulé' : 'Postuler'"
        :disabled="dejaPostule"
        class="page-offre__cta-button"
        @click="$emit('postuler')"
      />
      <CspButton
        v-else-if="modeCandidature === 'site'"
        variant="primary"
        size="lg"
        label="Postuler"
        icon="ri:external-link-line"
        aria-label="Postuler sur le site du recruteur (nouvel onglet)"
        class="page-offre__cta-button"
      />
      <CspButton
        v-else
        variant="primary"
        size="lg"
        label="Postuler par mail"
        icon="ri:mail-line"
        is-icon-left
        class="page-offre__cta-button"
        @click="modaleMail = true"
      />
      <p
        v-if="modeCandidature === 'plateforme' && !dejaPostule"
        class="page-offre__no-account"
      >
        Connexion avec FranceConnect obligatoire.
      </p>
    </div>

    <CspDialog
      :open="modaleMail"
      size="md"
      title="Postuler par mail"
      close-label="Fermer"
      @update:open="changerModaleMail"
    >
      <div class="page-offre__mail">
        <p>
          Envoyez votre CV et votre lettre de motivation à l’adresse ci-dessous, en indiquant la
          référence <strong>{{ offre.reference }}</strong> dans l’objet du mail.
        </p>
        <div class="page-offre__mail-adresse">
          <span>{{ ADRESSE_CANDIDATURE }}</span>
          <CspButton
            variant="secondary"
            size="sm"
            :icon="copie ? 'ri:check-line' : 'ri:file-copy-line'"
            is-icon-left
            :label="copie ? 'Copié' : 'Copier'"
            @click="copierAdresse"
          />
        </div>
      </div>
      <template #footer>
        <CspButton
          variant="secondary"
          label="Fermer"
          @click="changerModaleMail(false)"
        />
      </template>
    </CspDialog>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.page-offre__mail {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);

  p {
    margin: 0;
  }
}

.page-offre__mail-adresse {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--csp-space-3);
  padding: var(--csp-space-3) var(--csp-space-4);
  background-color: var(--background-alt-grey);
  font-weight: var(--csp-font-weight-bold);
  word-break: break-all;
}

.page-offre {
  min-height: 100vh;
  background-color: var(--background-alt-grey);
}

.page-offre__main {
  padding: var(--csp-space-8) var(--csp-space-6);
  display: flex;
  justify-content: center;
}

.page-offre__layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 20rem;
  gap: var(--csp-space-8);
  max-width: 64rem;
  width: 100%;
  align-items: start;
}

.page-offre__content {
  background-color: var(--background-default-grey);
  border-radius: 0.5rem;
  padding: var(--csp-space-8);
  box-shadow: inset 0 0 0 1px var(--border-default-grey);
}

.page-offre__breadcrumb {
  margin: 0 0 var(--csp-space-6);
  font-size: 0.8125rem;
  color: var(--text-mention-grey);

  ol {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: var(--csp-space-1);
    margin: 0;
    padding: 0;
    list-style: none;
  }

  li {
    display: inline-flex;
    align-items: center;
  }

  button {
    padding: 0;
    border: none;
    background: none;
    font: inherit;
    color: inherit;
    text-decoration: underline;
    cursor: pointer;

    &:focus-visible {
      outline: var(--focus-ring);
      outline-offset: var(--csp-focus-ring-offset);
    }
  }

  [aria-current] {
    color: var(--text-default-grey);
  }
}

.page-offre__header {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  padding-bottom: var(--csp-space-6);
  margin-bottom: var(--csp-space-6);
  border-bottom: 1px solid var(--border-default-grey);
}

.page-offre__title {
  margin: var(--csp-space-2) 0 0;
  font-size: 1.75rem;
  font-weight: 700;
  color: var(--text-title-grey);
  line-height: 1.2;
}

.page-offre__organisme {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  margin: 0;
  font-size: 1rem;
  color: var(--text-default-grey);
  font-weight: 500;
}

.page-offre__organisme-ligne {
  margin: 0;
  font-size: var(--csp-font-size-base);
  line-height: 1.5rem;
  color: var(--text-default-grey);
}

.page-offre__content :deep(.section-ouverte__titre) {
  margin: 0 0 var(--csp-space-3);
  font-size: 1.125rem;
}

.page-offre__service {
  color: var(--text-mention-grey);
  font-weight: 400;
}

.page-offre__meta {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-4);
  list-style: none;
  margin: var(--csp-space-2) 0 0;
  padding: 0;

  li {
    display: flex;
    align-items: center;
    gap: var(--csp-space-1);
    font-size: 0.875rem;
    color: var(--text-mention-grey);
  }
}

.page-offre__section {
  margin-bottom: var(--csp-space-6);

  &:last-child {
    margin-bottom: 0;
  }

  h2 {
    margin: 0 0 var(--csp-space-3);
    font-size: 1.125rem;
    font-weight: 700;
    color: var(--text-title-grey);
  }

  p {
    margin: 0;
    font-size: 0.9375rem;
    line-height: 1.6;
    color: var(--text-default-grey);
  }
}

.page-offre__list {
  margin: 0;
  padding-left: 1.25rem;
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  font-size: 0.9375rem;
  line-height: 1.5;
  color: var(--text-default-grey);
}

.page-offre__infos {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--csp-space-4);
  margin: 0;
}

.page-offre__info {
  dt {
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    color: var(--text-mention-grey);
    margin: 0 0 0.125rem;
  }

  dd {
    margin: 0;
    font-size: 0.9375rem;
    font-weight: 500;
    color: var(--text-default-grey);
  }
}

.page-offre__etapes {
  margin: 0;
  padding: 0;
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);

  li {
    display: flex;
    align-items: center;
    gap: var(--csp-space-3);
    font-size: 0.9375rem;
    color: var(--text-default-grey);
  }
}

.page-offre__etape-numero {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  width: 1.5rem;
  height: 1.5rem;
  border-radius: 50%;
  background-color: var(--background-contrast-blue-france);
  color: var(--text-action-high-blue-france);
  font-size: 0.75rem;
  font-weight: 700;
}

.page-offre__sidebar {
  position: sticky;
  top: var(--csp-space-6);
}

.page-offre__cta-card {
  display: flex;
  flex-direction: column;
}

.page-offre__cta-hint {
  display: flex;
  gap: var(--csp-space-2);
  margin: 0 0 var(--csp-space-4);
  padding: var(--csp-space-3);
  border-radius: 0.25rem;
  background-color: var(--background-alt-blue-france);
  color: var(--text-mention-grey);
  font-size: 0.8125rem;
  line-height: 1.4;
}

.page-offre__cta-button {
  width: 100%;
  justify-content: center;
}

.page-offre__no-account {
  margin: var(--csp-space-2) 0 0;
  text-align: center;
  font-size: 0.75rem;
  color: var(--text-mention-grey);
}

.page-offre__cta-separator {
  margin: var(--csp-space-4) 0;
}

.page-offre__cta-infos {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  margin: 0;

  dt {
    font-size: 0.75rem;
    color: var(--text-mention-grey);
    margin: 0;
  }

  dd {
    margin: 0.125rem 0 0;
    font-size: 0.875rem;
    font-weight: 500;
    color: var(--text-default-grey);
  }
}

@media (max-width: 56rem) {
  .page-offre__layout {
    grid-template-columns: 1fr;
  }

  .page-offre__sidebar {
    position: static;
    order: -1;
  }
}

.page-offre__barre {
  display: none;
}

@include bp.below(bp.$md) {
  .page-offre {
    padding-bottom: 7rem;
    background-color: var(--background-default-grey);
  }

  .page-offre__main {
    padding: var(--csp-space-4);
  }

  .page-offre__content {
    padding: 0;
    border-radius: 0;
    box-shadow: none;
  }

  .page-offre__breadcrumb {
    margin-bottom: var(--csp-space-4);
  }

  .page-offre__header {
    padding-bottom: var(--csp-space-4);
    margin-bottom: var(--csp-space-4);
  }

  .page-offre__meta {
    flex-direction: column;
    gap: var(--csp-space-2);
  }

  .page-offre__section.section-repliable {
    margin-bottom: 0;
  }

  .page-offre__sidebar {
    order: 0;
  }

  .page-offre__cta-actions {
    display: none;
  }

  .page-offre__cta-separator {
    display: none;
  }

  .page-offre__barre {
    position: fixed;
    right: 0;
    bottom: 0;
    left: 0;
    z-index: var(--csp-z-sticky);
    display: block;
    padding: var(--csp-space-3) var(--csp-space-4) var(--csp-space-4);
    border-top: 1px solid var(--border-default-grey);
    background: var(--background-default-grey);
    box-shadow: 0 -0.25rem 1rem rgb(0 0 18 / 8%);
  }
}
</style>
