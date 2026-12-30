<script setup lang="ts">
import CspBreadcrumb from '@/components/base/CspBreadcrumb/CspBreadcrumb.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import ListeLiens from '../../shared/suivi/ListeLiens.vue'

// Page Profil, ouverte depuis le menu du compte (demande d'Alice, 19/12/2026 : « simple »).
// Même structure que « Mon profil » de l'ATS : informations personnelles en lecture seule à
// gauche, issues de la connexion (FranceConnect ici, ProConnect dans l'ATS), encart d'aide à droite.
// Sur téléphone, pas de lien de retour : le menu du bas suffit (Alice, 30/12/2026).
// Sur téléphone, sans en-tête, les liens de service sont en bas du profil (Alice, 30/12/2026).
const emit = defineEmits<{ deconnexion: [] }>()
const LIENS = [
  { id: 'a-propos', label: 'À propos de Choisir le service public', icon: 'ri:information-line' },
  { id: 'aide', label: 'Aide', icon: 'ri:question-line' },
  { id: 'mentions', label: 'Mentions légales', icon: 'ri:file-text-line' },
  { id: 'deconnexion', label: 'Se déconnecter', icon: 'ri:logout-box-r-line' },
]

function choisir(id: string) {
  if (id === 'deconnexion') {
    emit('deconnexion')
  }
}
</script>

<template>
  <div class="profil">
    <CspBreadcrumb
      class="profil__fil"
      :items="[{ label: 'Suivi des opportunités', to: '/' }, { label: 'Profil' }]"
    />

    <header class="profil__entete">
      <h1 class="profil__titre">
        Mon profil
      </h1>
      <p class="profil__description">
        Consultez vos informations personnelles. Elles sont transmises aux recruteurs avec vos candidatures.
      </p>
    </header>

    <div class="profil__grille">
      <section class="profil__bloc">
        <h2 class="profil__bloc-titre">
          Informations personnelles
        </h2>
        <p class="profil__bloc-texte">
          Vos informations proviennent directement de votre connexion FranceConnect.
        </p>
        <div class="profil__champs">
          <CspInput
            model-value="Dapel"
            label="Nom"
            disabled
          />
          <CspInput
            model-value="Jean"
            label="Prénom"
            disabled
          />
          <CspInput
            class="profil__champ-large"
            model-value="jean.dapel@example.com"
            type="email"
            label="Courriel"
            disabled
          />
        </div>
      </section>

      <section class="profil__bloc profil__bloc--aide">
        <h2 class="profil__bloc-titre">
          En savoir plus sur FranceConnect
        </h2>
        <p class="profil__bloc-texte">
          La connexion à votre espace candidat passe par FranceConnect. Pour en savoir plus, consultez le site de FranceConnect.
        </p>
        <CspButton
          class="profil__lien"
          as="a"
          href="https://franceconnect.gouv.fr/"
          target="_blank"
          rel="noopener"
          variant="tertiary-no-outline"
          size="sm"
          icon="ri:arrow-right-line"
          label="Qu’est-ce que FranceConnect ?"
        />
      </section>
    </div>

    <ListeLiens
      class="profil__liens"
      titre="Plus"
      :liens="LIENS"
      @choisir="choisir"
    />
  </div>
</template>

<style scoped lang="scss">
// Titres et introductions alignés sur « Suivi des opportunités » (Alice, 30/12/2026).
@use '@/styles/breakpoints' as bp;

.profil {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
}

.profil .profil__fil {
  display: none;
}

.profil__entete {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-1);
}

.profil__titre {
  margin: 0;
  font-size: var(--csp-font-size-2xl);
  font-weight: var(--csp-font-weight-bold);
  line-height: 2.25rem;
  color: var(--text-title-grey);
}

.profil__description {
  margin: 0;
  font-size: var(--csp-font-size-md);
  line-height: 1.5rem;
  color: var(--text-mention-grey);
}

.profil__grille {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--csp-space-6);
  align-items: start;
  margin-top: var(--csp-space-4);
}

.profil__bloc {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  padding: var(--csp-space-4);
  border: 1px solid var(--border-default-grey);
}

.profil__bloc-titre {
  margin: 0;
  font-size: var(--csp-font-size-base);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}

.profil__bloc-texte {
  margin: 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.profil__champs {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--csp-space-4);
  margin-top: var(--csp-space-4);
}

.profil__lien {
  align-self: flex-start;
}

@include bp.from(bp.$md) {
  .profil__titre {
    font-size: 2rem;
    line-height: 2.5rem;
  }

  .profil__description {
    font-size: var(--csp-font-size-base);
  }

  .profil__liens {
    display: none;
  }

  .profil .profil__fil {
    display: block;
    margin: 0;
  }

  .profil__grille {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .profil__champs {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .profil__champ-large {
    grid-column: 1 / -1;
  }
}
</style>
