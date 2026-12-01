import{n as e}from"./rolldown-runtime-sJBDdmOt.js";import{bt as t,h as n,t as r}from"./vue.esm-bundler-Dd3q7Z8b.js";import{n as i,t as a}from"./CspButton-0bXO2IAB.js";import{n as o,t as s}from"./CspCheckboxGroup-CJJEo1-h.js";import{n as c,t as l}from"./CspFiltersDrawer-BW4WIjHI.js";var u,d,f;function p(){return(p=e((()=>{r(),i(),o(),c(),u={title:`Compositions/Génériques/CspFiltersDrawer`,component:l,tags:[`autodocs`],parameters:{controls:{disable:!0},docs:{description:{component:"Tiroir de filtres : les champs passés dans le slot par défaut, suivis des boutons « Appliquer les filtres » et « Réinitialiser ». Émet `apply` et `reset` ; `canReset` active la réinitialisation."}}},args:{open:!1,canReset:!1},render:()=>({components:{CspButton:a,CspCheckboxGroup:s,CspFiltersDrawer:l},setup(){let e=t(!1),r=t([]);return{open:e,statuts:r,canReset:n(()=>r.value.length>0),options:[{value:`brouillon`,label:`Brouillon`},{value:`publie`,label:`Publié`},{value:`archive`,label:`Archivé`}]}},template:`
      <CspButton
        label="Filtres"
        variant="tertiary"
        icon="ri:filter-line"
        is-icon-left
        @click="open = true"
      />
      <CspFiltersDrawer
        v-model:open="open"
        :can-reset="canReset"
        @apply="open = false"
        @reset="statuts = []"
      >
        <CspCheckboxGroup
          v-model="statuts"
          label="Statut"
          :options="options"
        />
      </CspFiltersDrawer>
    `})},d={},f=[`Default`],d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{}`,...d.parameters?.docs?.source}}}})))()}p();export{d as Default,f as __namedExportsOrder,u as default};