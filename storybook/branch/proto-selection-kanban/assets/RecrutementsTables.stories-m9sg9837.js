import{n as e}from"./rolldown-runtime-sJBDdmOt.js";import{bt as t,t as n}from"./vue.esm-bundler-Dd3q7Z8b.js";import{n as r,r as i,t as a}from"./recrutements-D64SVZ8X.js";import{n as o,t as s}from"./CspDataTable-BJJpDadN.js";import{n as c,r as l,t as u}from"./columns-CZiHtN0c.js";var d,f,p,m,h;function g(){return(g=e((()=>{n(),o(),i(),l(),d={title:`Compositions/ATS/Recrutements`,component:s,tags:[`autodocs`],parameters:{layout:`padded`,docs:{description:{component:`Tables métier des recrutements : CspDataTable composé avec les définitions de colonnes de la feature (columns.ts)`}}}},f={name:`Recrutements en cours`,render:()=>({components:{CspDataTable:s},setup(){return{page:t(1),rows:a,columns:u}},template:`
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
    `})},p={name:`Recrutements terminés`,render:()=>({components:{CspDataTable:s},setup(){return{page:t(1),rows:r,columns:c}},template:`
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
    `})},m={name:`État vide`,render:()=>({components:{CspDataTable:s},setup(){return{columns:u}},template:`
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