import{n as e}from"./rolldown-runtime-sJBDdmOt.js";import{bt as t,t as n}from"./vue.esm-bundler-Dd3q7Z8b.js";import{n as r,t as i}from"./CspButton-0bXO2IAB.js";import{n as a,t as o}from"./CspUnsavedChangesDialog-C4gtzVs6.js";var s,c,l;function u(){return(u=e((()=>{n(),r(),a(),s={title:`Éléments/Génériques/CspUnsavedChangesDialog`,component:o,tags:[`autodocs`],parameters:{controls:{disable:!0},docs:{description:{component:"Confirmation demandée avant de quitter une saisie non enregistrée. Émet `keepEditing` sur « Reprendre la modification », la touche Échap et le clic en dehors, et `leave` sur « Quitter sans enregistrer ». Se pilote avec `useUnsavedChangesGuard`."}}},args:{open:!1},render:()=>({components:{CspButton:i,CspUnsavedChangesDialog:o},setup(){return{open:t(!1)}},template:`
      <CspButton
        label="Quitter la saisie"
        variant="primary"
        @click="open = true"
      />
      <CspUnsavedChangesDialog
        :open="open"
        @keep-editing="open = false"
        @leave="open = false"
      />
    `})},c={},l=[`Default`],c.parameters={...c.parameters,docs:{...c.parameters?.docs,source:{originalSource:`{}`,...c.parameters?.docs?.source}}}})))()}u();export{c as Default,l as __namedExportsOrder,s as default};