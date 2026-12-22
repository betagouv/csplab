import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{S as t,d as n,gt as r,vt as i}from"./iframe-khqi-oYk.js";import{n as a,t as o}from"./CspTag-Dw4RAwbC.js";import{n as s,t as c}from"./CspPagination-BJ5UCNo5.js";import{n as l,t as u}from"./CspButton-B73EbyN9.js";import{n as d,t as f}from"./CspDataTable-CxZlmFMS.js";function p(){let e=i(new Set),n=t(()=>e.value.size);function r(t){let n=new Set(e.value);n.has(t)?n.delete(t):n.add(t),e.value=n}function a(t){let n=t.length>0&&t.every(t=>e.value.has(t)),r=new Set(e.value);n?t.forEach(e=>r.delete(e)):t.forEach(e=>r.add(e)),e.value=r}return{count:n,selectedIds:e,toggle:r,toggleVisible:a}}function m(e){return()=>({components:{CspDataTable:f,CspTag:o},setup(){return{columns:_,demos:r(e.map(e=>{let t=p();return{...e,count:t.count,selectedIds:t.selectedIds,onToggleRow:e=>t.toggle(e),onToggleAll:e=>t.toggleVisible(e)}}))}},template:`
      <StoryExamples>
        <StoryExample
          v-for="demo in demos"
          :key="demo.name"
          :label="demo.name + (demo.selectionMode === 'none' ? '' : ' : ' + demo.count + ' sélectionnée(s)')"
        >
          <CspDataTable
            :rows="demo.rows"
            :columns="columns"
            :row-key="(row) => row.id"
            caption="Tableau de données"
            :selection-mode="demo.selectionMode"
            :selected-ids="demo.selectedIds"
            :selection-label="(row) => 'Sélectionner ' + row.libelle"
            :size="demo.size"
            :empty-label="demo.emptyLabel"
            @toggle-row="demo.onToggleRow"
            @toggle-all="demo.onToggleAll"
          >
            <template #cell-categorie="{ value }">
              <CspTag :label="String(value)" variant="static" size="sm" />
            </template>
            <template #cell-quantite="{ value }">
              <strong>{{ value }}</strong>
            </template>
          </CspDataTable>
        </StoryExample>
      </StoryExamples>
    `})}var h,g,_,v,y,b,x,S,C,w,T,E;function D(){return(D=e((()=>{n(),l(),s(),a(),d(),h=[{id:`1`,libelle:`Alpha`,reference:`REF-001`,categorie:`Catégorie A`,date:`15/02/26`,quantite:24},{id:`2`,libelle:`Bravo`,reference:`REF-002`,categorie:`Catégorie B`,date:`12/02/26`,quantite:18},{id:`3`,libelle:`Charlie`,reference:`REF-003`,categorie:`Catégorie A`,date:`10/02/26`,quantite:31},{id:`4`,libelle:`Delta`,reference:`REF-004`,categorie:`Catégorie C`,date:`08/02/26`,quantite:12},{id:`5`,libelle:`Echo`,reference:`REF-005`,categorie:`Catégorie B`,date:`05/02/26`,quantite:27},{id:`6`,libelle:`Foxtrot`,reference:`REF-006`,categorie:`Catégorie A`,date:`03/02/26`,quantite:9},{id:`7`,libelle:`Golf`,reference:`REF-007`,categorie:`Catégorie C`,date:`01/02/26`,quantite:15},{id:`8`,libelle:`Hotel`,reference:`REF-008`,categorie:`Catégorie B`,date:`29/01/26`,quantite:22}],g=h.slice(0,4),_=[{id:`libelle`,header:`Libellé`,sortable:!0,width:`26%`,accessor:e=>e.libelle},{id:`reference`,header:`Référence`,sortable:!0,width:`18%`,accessor:e=>e.reference},{id:`categorie`,header:`Catégorie`,sortable:!0,width:`22%`,accessor:e=>e.categorie},{id:`date`,header:`Date`,sortable:!0,width:`16%`,accessor:e=>e.date},{id:`quantite`,header:`Quantité`,sortable:!0,align:`end`,width:`18%`,accessor:e=>e.quantite}],v={title:`Compositions/Génériques/CspDataTable`,component:f,tags:[`autodocs`],parameters:{layout:`padded`,controls:{include:[`selectionMode`,`activationMode`,`size`,`pageSize`]},docs:{description:{component:"Table de données générique avec tri, densité, pagination et sélection. Les cellules riches passent par les slots `cell-*`, les en-têtes par `header-*`, et le footer reçoit le contexte de pagination."}}},argTypes:{selectionMode:{control:{type:`radio`},options:[`none`,`checkbox`,`row`],description:`Mode de sélection des lignes : aucun, case à cocher uniquement, ou clic sur toute la ligne.`,table:{defaultValue:{summary:`none`}}},activationMode:{control:{type:`radio`},options:[`none`,`row`,`cell`],description:'Mode d’activation (navigation / ouverture d’un drawer) : aucun, clic sur toute la ligne, ou clic sur une cible précise exposée via le helper `activate` du slot de cellule. `row` est ignoré si `selectionMode="row"`.',table:{defaultValue:{summary:`none`}}},size:{control:{type:`radio`},options:[`sm`,`md`,`lg`],description:`Densité d’affichage des lignes.`,table:{defaultValue:{summary:`default`}}},pageSize:{control:{type:`number`,min:1,step:1},description:`Nombre de lignes affichées par page.`,table:{defaultValue:{summary:`5`}}}},args:{selectionMode:`row`,size:`md`,pageSize:5},render:e=>({components:{CspDataTable:f,CspTag:o},setup(){let t=p();return{args:e,columns:_,count:t.count,rows:h,selectedIds:t.selectedIds,onToggleRow:e=>t.toggle(e),onToggleAll:e=>t.toggleVisible(e)}},template:`
      <StoryExample :label="count + ' sélectionnée(s)'">
        <CspDataTable
          :rows="rows"
          :columns="columns"
          :row-key="(row) => row.id"
          caption="Tableau de données"
          :selection-mode="args.selectionMode"
          :selected-ids="selectedIds"
          :selection-label="(row) => 'Sélectionner ' + row.libelle"
          :size="args.size"
          :page-size="args.pageSize"
          @toggle-row="onToggleRow"
          @toggle-all="onToggleAll"
        >
          <template #cell-categorie="{ value }">
            <CspTag :label="String(value)" variant="static" size="sm" />
          </template>
          <template #cell-quantite="{ value }">
            <strong>{{ value }}</strong>
          </template>
        </CspDataTable>
      </StoryExample>
    `})},y={name:`Par défaut`},b={name:`Tailles`,render:()=>({components:{CspDataTable:f,CspTag:o},setup(){return{columns:_,rows:g,sizes:[`sm`,`md`,`lg`]}},template:`
      <StoryExamples>
        <StoryExample
          v-for="s in sizes"
          :key="s"
          :label="s"
        >
          <CspDataTable
            :rows="rows"
            :columns="columns"
            :row-key="(row) => row.id"
            caption="Tableau de données"
            :size="s"
            :page-size="3"
          >
            <template #cell-categorie="{ value }">
              <CspTag :label="String(value)" variant="static" size="sm" />
            </template>
            <template #cell-quantite="{ value }">
              <strong>{{ value }}</strong>
            </template>
          </CspDataTable>
        </StoryExample>
      </StoryExamples>
    `}),parameters:{controls:{disable:!0},docs:{description:{story:`Compare rapidement les trois densités supportées par la table.`}}}},x=[{id:`libelle`,header:`Libellé du produit`,sortable:!0,accessor:e=>e.libelle},{id:`reference`,header:`Référence interne`,sortable:!0,accessor:e=>e.reference},{id:`categorie`,header:`Catégorie de classement`,sortable:!0,accessor:e=>e.categorie},{id:`date`,header:`Date de dernière mise à jour`,sortable:!0,accessor:e=>e.date},{id:`quantite`,header:`Quantité en stock`,sortable:!0,align:`end`,accessor:e=>e.quantite}],S={name:`Pied personnalisé`,render:()=>({components:{CspDataTable:f,CspPagination:c,CspTag:o},setup(){return{columns:_,rows:h}},template:`
      <CspDataTable
        :rows="rows"
        :columns="columns"
        :row-key="(row) => row.id"
        caption="Tableau de données"
        :page-size="5"
      >
        <template #cell-categorie="{ value }">
          <CspTag :label="String(value)" variant="static" size="sm" />
        </template>
        <template #footer="{ page, pageCount, setPage }">
          <CspPagination
            :page="page"
            :page-count="pageCount"
            @update:page="setPage"
          />
        </template>
      </CspDataTable>
    `}),parameters:{controls:{disable:!0},docs:{description:{story:"Le slot `footer` remplace le pied par défaut et reçoit le contexte de pagination."}}}},C={name:`Débordement (scroll horizontal)`,render:()=>({components:{CspDataTable:f,CspTag:o},setup(){return{columns:x,rows:g}},template:`
      <StoryExamples narrow>
        <CspDataTable
          :rows="rows"
          :columns="columns"
          :row-key="(row) => row.id"
          caption="Tableau de données"
        >
          <template #cell-categorie="{ value }">
            <CspTag :label="String(value)" variant="static" size="sm" />
          </template>
          <template #cell-quantite="{ value }">
            <strong>{{ value }}</strong>
          </template>
        </CspDataTable>
      </StoryExamples>
    `}),parameters:{controls:{disable:!0},docs:{description:{story:`Dans un conteneur trop étroit, la zone de contenu défile horizontalement.`}}}},w={name:`Modes de sélection`,render:m([{name:`Aucune sélection`,rows:h.slice(0,5),size:`md`,selectionMode:`none`},{name:`Sélection par checkbox`,rows:h.slice(0,5),size:`md`,selectionMode:`checkbox`},{name:`Sélection par ligne`,rows:h.slice(0,5),size:`md`,selectionMode:`row`},{name:`État vide`,rows:[],size:`md`,selectionMode:`none`,emptyLabel:`Aucun élément`}]),parameters:{controls:{disable:!0},docs:{description:{story:`Compare les trois comportements de sélection attendus : aucun, checkbox uniquement, ou sélection par clic sur toute la ligne.`}}}},T={name:`Modes d’activation`,render:()=>({components:{CspButton:u,CspDataTable:f,CspTag:o},setup(){let e=i(null);return{columns:_,rows:h.slice(0,5),lastActivated:e,onActivate:t=>{e.value=t}}},template:`
      <StoryExamples>
        <p>
          Dernière ligne activée : <strong>{{ lastActivated ?? '—' }}</strong>
        </p>

        <StoryExample label="Activation par ligne (clic n’importe où sur la ligne)">
          <CspDataTable
            :rows="rows"
            :columns="columns"
            :row-key="(row) => row.id"
            caption="Tableau de données — activation ligne"
            activation-mode="row"
            @activate="onActivate"
          >
            <template #cell-categorie="{ value }">
              <CspTag :label="String(value)" variant="static" size="sm" />
            </template>
          </CspDataTable>
        </StoryExample>

        <StoryExample label="Activation par cellule (seul le libellé est cliquable)">
          <CspDataTable
            :rows="rows"
            :columns="columns"
            :row-key="(row) => row.id"
            caption="Tableau de données — activation cellule"
            activation-mode="cell"
            @activate="onActivate"
          >
            <template #cell-libelle="{ value, activate }">
              <CspButton
                :label="String(value)"
                variant="tertiary-no-outline"
                size="sm"
                @click.stop="activate"
              />
            </template>
            <template #cell-categorie="{ value }">
              <CspTag :label="String(value)" variant="static" size="sm" />
            </template>
          </CspDataTable>
        </StoryExample>
      </StoryExamples>
    `}),parameters:{controls:{disable:!0},docs:{description:{story:"Active une ligne (navigation ou ouverture d’un drawer) soit au clic sur toute la ligne (`row`), soit au clic sur une cible précise rendue dans un slot de cellule via le helper `activate` (`cell`). En mode `cell`, le déclencheur reste un vrai bouton focusable au clavier."}}}},E=[`DefaultDemo`,`Sizes`,`CustomFooter`,`Overflow`,`StateVariants`,`ActivationModes`],y.parameters={...y.parameters,docs:{...y.parameters?.docs,source:{originalSource:`{
  name: 'Par défaut'
}`,...y.parameters?.docs?.source}}},b.parameters={...b.parameters,docs:{...b.parameters?.docs,source:{originalSource:`{
  name: 'Tailles',
  render: () => ({
    components: {
      CspDataTable,
      CspTag
    },
    setup() {
      return {
        columns: COLUMNS,
        rows: SHORT_ROWS,
        sizes: ['sm', 'md', 'lg'] as const
      };
    },
    template: \`
      <StoryExamples>
        <StoryExample
          v-for="s in sizes"
          :key="s"
          :label="s"
        >
          <CspDataTable
            :rows="rows"
            :columns="columns"
            :row-key="(row) => row.id"
            caption="Tableau de données"
            :size="s"
            :page-size="3"
          >
            <template #cell-categorie="{ value }">
              <CspTag :label="String(value)" variant="static" size="sm" />
            </template>
            <template #cell-quantite="{ value }">
              <strong>{{ value }}</strong>
            </template>
          </CspDataTable>
        </StoryExample>
      </StoryExamples>
    \`
  }),
  parameters: {
    controls: {
      disable: true
    },
    docs: {
      description: {
        story: 'Compare rapidement les trois densités supportées par la table.'
      }
    }
  }
}`,...b.parameters?.docs?.source}}},S.parameters={...S.parameters,docs:{...S.parameters?.docs,source:{originalSource:`{
  name: 'Pied personnalisé',
  render: () => ({
    components: {
      CspDataTable,
      CspPagination,
      CspTag
    },
    setup() {
      return {
        columns: COLUMNS,
        rows: DEMO_ROWS
      };
    },
    template: \`
      <CspDataTable
        :rows="rows"
        :columns="columns"
        :row-key="(row) => row.id"
        caption="Tableau de données"
        :page-size="5"
      >
        <template #cell-categorie="{ value }">
          <CspTag :label="String(value)" variant="static" size="sm" />
        </template>
        <template #footer="{ page, pageCount, setPage }">
          <CspPagination
            :page="page"
            :page-count="pageCount"
            @update:page="setPage"
          />
        </template>
      </CspDataTable>
    \`
  }),
  parameters: {
    controls: {
      disable: true
    },
    docs: {
      description: {
        story: 'Le slot \`footer\` remplace le pied par défaut et reçoit le contexte de pagination.'
      }
    }
  }
}`,...S.parameters?.docs?.source}}},C.parameters={...C.parameters,docs:{...C.parameters?.docs,source:{originalSource:`{
  name: 'Débordement (scroll horizontal)',
  render: () => ({
    components: {
      CspDataTable,
      CspTag
    },
    setup() {
      return {
        columns: WIDE_COLUMNS,
        rows: SHORT_ROWS
      };
    },
    template: \`
      <StoryExamples narrow>
        <CspDataTable
          :rows="rows"
          :columns="columns"
          :row-key="(row) => row.id"
          caption="Tableau de données"
        >
          <template #cell-categorie="{ value }">
            <CspTag :label="String(value)" variant="static" size="sm" />
          </template>
          <template #cell-quantite="{ value }">
            <strong>{{ value }}</strong>
          </template>
        </CspDataTable>
      </StoryExamples>
    \`
  }),
  parameters: {
    controls: {
      disable: true
    },
    docs: {
      description: {
        story: 'Dans un conteneur trop étroit, la zone de contenu défile horizontalement.'
      }
    }
  }
}`,...C.parameters?.docs?.source}}},w.parameters={...w.parameters,docs:{...w.parameters?.docs,source:{originalSource:`{
  name: 'Modes de sélection',
  render: createStateGalleryRender([{
    name: 'Aucune sélection',
    rows: DEMO_ROWS.slice(0, 5),
    size: 'md',
    selectionMode: 'none'
  }, {
    name: 'Sélection par checkbox',
    rows: DEMO_ROWS.slice(0, 5),
    size: 'md',
    selectionMode: 'checkbox'
  }, {
    name: 'Sélection par ligne',
    rows: DEMO_ROWS.slice(0, 5),
    size: 'md',
    selectionMode: 'row'
  }, {
    name: 'État vide',
    rows: [],
    size: 'md',
    selectionMode: 'none',
    emptyLabel: 'Aucun élément'
  }]),
  parameters: {
    controls: {
      disable: true
    },
    docs: {
      description: {
        story: 'Compare les trois comportements de sélection attendus : aucun, checkbox uniquement, ou sélection par clic sur toute la ligne.'
      }
    }
  }
}`,...w.parameters?.docs?.source}}},T.parameters={...T.parameters,docs:{...T.parameters?.docs,source:{originalSource:`{
  name: 'Modes d’activation',
  render: () => ({
    components: {
      CspButton,
      CspDataTable,
      CspTag
    },
    setup() {
      const lastActivated = ref<string | null>(null);
      const onActivate = (id: string): void => {
        lastActivated.value = id;
      };
      return {
        columns: COLUMNS,
        rows: DEMO_ROWS.slice(0, 5),
        lastActivated,
        onActivate
      };
    },
    template: \`
      <StoryExamples>
        <p>
          Dernière ligne activée : <strong>{{ lastActivated ?? '—' }}</strong>
        </p>

        <StoryExample label="Activation par ligne (clic n’importe où sur la ligne)">
          <CspDataTable
            :rows="rows"
            :columns="columns"
            :row-key="(row) => row.id"
            caption="Tableau de données — activation ligne"
            activation-mode="row"
            @activate="onActivate"
          >
            <template #cell-categorie="{ value }">
              <CspTag :label="String(value)" variant="static" size="sm" />
            </template>
          </CspDataTable>
        </StoryExample>

        <StoryExample label="Activation par cellule (seul le libellé est cliquable)">
          <CspDataTable
            :rows="rows"
            :columns="columns"
            :row-key="(row) => row.id"
            caption="Tableau de données — activation cellule"
            activation-mode="cell"
            @activate="onActivate"
          >
            <template #cell-libelle="{ value, activate }">
              <CspButton
                :label="String(value)"
                variant="tertiary-no-outline"
                size="sm"
                @click.stop="activate"
              />
            </template>
            <template #cell-categorie="{ value }">
              <CspTag :label="String(value)" variant="static" size="sm" />
            </template>
          </CspDataTable>
        </StoryExample>
      </StoryExamples>
    \`
  }),
  parameters: {
    controls: {
      disable: true
    },
    docs: {
      description: {
        story: 'Active une ligne (navigation ou ouverture d’un drawer) soit au clic sur toute la ligne (\`row\`), soit au clic sur une cible précise rendue dans un slot de cellule via le helper \`activate\` (\`cell\`). En mode \`cell\`, le déclencheur reste un vrai bouton focusable au clavier.'
      }
    }
  }
}`,...T.parameters?.docs?.source}}}})))()}D();export{T as ActivationModes,S as CustomFooter,y as DefaultDemo,C as Overflow,b as Sizes,w as StateVariants,E as __namedExportsOrder,v as default};