<script setup lang="ts">
import type { OffreRole, Role } from '../types'
import { RadioGroupRoot } from 'reka-ui'
import { computed, useId } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspRadio from '@/components/base/CspRadio/CspRadio.vue'
import CspRadioGroup from '@/components/base/CspRadioGroup/CspRadioGroup.vue'
import { OFFRE_ROLE_GRANTS, OFFRE_ROLE_OPTIONS, ROLE_FIELD_LABEL, ROLE_OPTIONS, ROLE_PERMISSIONS } from '../constants/organisme'

const role = defineModel<Role>('role', { required: true })
const offreRole = defineModel<OffreRole>('offreRole', { required: true })

const hintId = useId()

const permissions = computed(() => [
  ...ROLE_PERMISSIONS,
  { label: 'Offres d\'emploi', grants: { superviseur: true, agent: OFFRE_ROLE_GRANTS[offreRole.value] } },
])

function selectRole(value: unknown): void {
  const option = ROLE_OPTIONS.find(candidate => candidate.value === value)
  if (option) {
    role.value = option.value
  }
}
</script>

<template>
  <RadioGroupRoot
    :model-value="role"
    :aria-describedby="hintId"
    as="fieldset"
    class="organisme-role-picker"
    name="role"
    @update:model-value="selectRole"
  >
    <legend class="organisme-role-picker__legend">
      {{ ROLE_FIELD_LABEL }}
    </legend>
    <p
      :id="hintId"
      class="organisme-role-picker__hint"
    >
      Ce rôle s'applique à tout l'organisme. Le rôle dans chaque recrutement se choisit à part.
    </p>

    <table class="organisme-role-picker__table">
      <thead>
        <tr>
          <td class="organisme-role-picker__corner" />
          <th
            v-for="option in ROLE_OPTIONS"
            :key="option.value"
            scope="col"
            class="organisme-role-picker__role"
            :class="{ 'organisme-role-picker__role--selected': option.value === role }"
          >
            <CspRadio
              class="organisme-role-picker__radio"
              :value="option.value"
              :label="option.label"
              :hint="option.hint"
            >
              <span class="organisme-role-picker__role-label">{{ option.label }}</span>
            </CspRadio>
          </th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="permission in permissions"
          :key="permission.label"
        >
          <th
            scope="row"
            class="organisme-role-picker__permission"
          >
            {{ permission.label }}
          </th>
          <td
            v-for="option in ROLE_OPTIONS"
            :key="option.value"
            class="organisme-role-picker__grant"
            :class="{ 'organisme-role-picker__grant--selected': option.value === role }"
          >
            <template v-if="typeof permission.grants[option.value] === 'string'">
              {{ permission.grants[option.value] }}
            </template>
            <template v-else-if="permission.grants[option.value]">
              <CspIcon
                name="ri:check-line"
                size="1.25rem"
                class="organisme-role-picker__granted"
              />
              <span class="sr-only">Oui</span>
            </template>
            <template v-else>
              <span
                class="organisme-role-picker__denied"
                aria-hidden="true"
              >—</span>
              <span class="sr-only">Non</span>
            </template>
          </td>
        </tr>
      </tbody>
    </table>
  </RadioGroupRoot>

  <CspRadioGroup
    v-if="role === 'agent'"
    v-model="offreRole"
    label="Droits de l'utilisateur sur les offres d'emploi"
    hint="Une offre d'emploi est l'annonce d'un poste à pourvoir, publiée sur Choisir le service public pour recevoir des candidatures."
    name="offre-role"
    :options="OFFRE_ROLE_OPTIONS"
  />
</template>

<style scoped lang="scss">
@use '@/styles/field';

.organisme-role-picker {
  min-width: 0;
  margin: 0;
  padding: 0;
  border: none;
}

.organisme-role-picker__legend {
  @include field.legend;

  margin-bottom: var(--csp-field-hint-gap);
  padding: 0;
  font-size: var(--csp-font-size-base);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-default-grey);
}

.organisme-role-picker__hint {
  clear: both;
  margin: 0 0 var(--csp-space-3);
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.organisme-role-picker__table {
  width: 100%;
  border: 1px solid var(--csp-surface-border-color);
  border-collapse: collapse;
  table-layout: fixed;

  tr:not(:last-child),
  thead tr {
    border-bottom: 1px solid var(--csp-divider-color);
  }
}

.organisme-role-picker__corner {
  width: 38%;
}

.organisme-role-picker__role,
.organisme-role-picker__permission,
.organisme-role-picker__grant {
  padding: var(--csp-space-3);
  font-weight: inherit;
  text-align: start;
}

.organisme-role-picker__role {
  vertical-align: top;
}

.organisme-role-picker__role--selected,
.organisme-role-picker__grant--selected {
  position: relative;
  background: var(--background-contrast-blue-france);

  &::after {
    content: '';
    position: absolute;
    inset: -1px;
    border-inline: 2px solid var(--border-active-blue-france);
    pointer-events: none;
  }
}

.organisme-role-picker__role--selected::after {
  border-top: 2px solid var(--border-active-blue-france);
}

tr:last-child > .organisme-role-picker__grant--selected::after {
  border-bottom: 2px solid var(--border-active-blue-france);
}

.organisme-role-picker__radio {
  vertical-align: top;
}

.organisme-role-picker__role-label {
  font-weight: var(--csp-font-weight-bold);
}

.organisme-role-picker__granted {
  color: var(--text-default-success);
}

.organisme-role-picker__denied {
  color: var(--text-mention-grey);
}
</style>
