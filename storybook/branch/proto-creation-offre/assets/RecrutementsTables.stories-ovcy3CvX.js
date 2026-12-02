import{n as e}from"./rolldown-runtime-sJBDdmOt.js";import{Mt as t,p as n}from"./iframe-C4Di5vzm.js";import{n as r,t as i}from"./CspDataTable-0MKiMI4i.js";import{c as a,l as o,n as s,r as c,s as l,t as u}from"./columns-CLUAFu3s.js";var d,f,p,m,h;function g(){return(g=e((()=>{n(),r(),o(),c(),d={title:`Compositions/ATS/Recrutements`,component:i,tags:[`autodocs`],parameters:{layout:`padded`,docs:{description:{component:`Tables métier des recrutements : CspDataTable composé avec les définitions de colonnes de la feature (columns.ts)`}}}},f={name:`Recrutements en cours`,render:()=>({components:{CspDataTable:i},setup(){return{page:t(1),rows:l,columns:u}},template:`
      <CspDataTable
        v-model:page="page"
        :rows="rows"
        :columns="columns"
        :row-key="row => row.uuid"
        activation-mode="cell"
        caption="Recrutements en cours"
        empty-label="Aucun recrutement en cours"
        :page-size="10"
      />
    `})},p={name:`Recrutements terminés`,render:()=>({components:{CspDataTable:i},setup(){return{page:t(1),rows:a,columns:s}},template:`
      <CspDataTable
        v-model:page="page"
        :rows="rows"
        :columns="columns"
        :row-key="row => row.uuid"
        activation-mode="cell"
        caption="Recrutements terminés"
        empty-label="Aucun recrutement terminé"
        :page-size="10"
      />
    `})},m={name:`État vide`,render:()=>({components:{CspDataTable:i},setup(){return{columns:u}},template:`
      <CspDataTable
        :rows="[]"
        :columns="columns"
        :row-key="row => row.uuid"
        caption="Recrutements en cours"
        empty-label="Aucun recrutement en cours"
        :page-size="10"
      />
    `})},h=[`EnCours`,`Archivees`,`EtatVide`],f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  name: 'Recrutements en cours',
  render: () => ({
    components: {
      CspDataTable
    },
    setup() {
      const page = ref(1);
      return {
        page,
        rows: RECRUTEMENTS_ACTIFS,
        columns: RECRUTEMENTS_ACTIFS_COLUMNS
      };
    },
    template: \`
      <CspDataTable
        v-model:page="page"
        :rows="rows"
        :columns="columns"
        :row-key="row => row.uuid"
        activation-mode="cell"
        caption="Recrutements en cours"
        empty-label="Aucun recrutement en cours"
        :page-size="10"
      />
    \`
  })
}`,...f.parameters?.docs?.source}}},p.parameters={...p.parameters,docs:{...p.parameters?.docs,source:{originalSource:`{
  name: 'Recrutements terminés',
  render: () => ({
    components: {
      CspDataTable
    },
    setup() {
      const page = ref(1);
      return {
        page,
        rows: RECRUTEMENTS_ARCHIVES,
        columns: RECRUTEMENTS_ARCHIVES_COLUMNS
      };
    },
    template: \`
      <CspDataTable
        v-model:page="page"
        :rows="rows"
        :columns="columns"
        :row-key="row => row.uuid"
        activation-mode="cell"
        caption="Recrutements terminés"
        empty-label="Aucun recrutement terminé"
        :page-size="10"
      />
    \`
  })
}`,...p.parameters?.docs?.source}}},m.parameters={...m.parameters,docs:{...m.parameters?.docs,source:{originalSource:`{
  name: 'État vide',
  render: () => ({
    components: {
      CspDataTable
    },
    setup() {
      return {
        columns: RECRUTEMENTS_ACTIFS_COLUMNS
      };
    },
    template: \`
      <CspDataTable
        :rows="[]"
        :columns="columns"
        :row-key="row => row.uuid"
        caption="Recrutements en cours"
        empty-label="Aucun recrutement en cours"
        :page-size="10"
      />
    \`
  })
}`,...m.parameters?.docs?.source}}}})))()}g();export{p as Archivees,f as EnCours,m as EtatVide,h as __namedExportsOrder,d as default};