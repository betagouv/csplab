import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{d as t,rt as n,yt as r}from"./iframe-C4MmEOCk.js";import{n as i,t as a}from"./CspSelect-Q3EUlMiX.js";var o,s,c,l,u,d,f;function p(){return(p=e((()=>{t(),i(),o=[{value:`option-1`,label:`Option 1`},{value:`option-2`,label:`Option 2`},{value:`option-3`,label:`Option 3`},{value:`option-4`,label:`Option 4`},{value:`option-5`,label:`Option 5`,disabled:!0}],s={title:`Éléments/Génériques/CspSelect`,component:a,tags:[`autodocs`],parameters:{controls:{include:[`modelValue`,`options`,`placeholder`,`size`,`disabled`,`error`,`errorMessage`,`label`]},docs:{description:{component:"Sélecteur générique construit sur la primitive `reka-ui` Select. Gère le focus, la navigation clavier et l'accessibilité. Contrôlé via `v-model`."}}},argTypes:{modelValue:{control:{type:`text`},description:`Valeur sélectionnée (v-model).`,table:{type:{summary:`string`}}},options:{control:!1,description:"Liste des options. Chaque option a une `value`, un `label` et un `disabled` optionnel.",table:{type:{summary:`CspSelectOption[]`}}},placeholder:{control:{type:`text`},description:`Texte affiché quand aucune valeur n'est sélectionnée.`,table:{type:{summary:`string`},defaultValue:{summary:`Sélectionner…`}}},size:{control:{type:`radio`},options:[`sm`,`md`,`lg`],description:`Taille du déclencheur.`,table:{type:{summary:`sm | md | lg`},defaultValue:{summary:`md`}}},disabled:{control:{type:`boolean`},description:`Désactive le sélecteur.`,table:{type:{summary:`boolean`},defaultValue:{summary:`false`}}},error:{control:{type:`boolean`},description:`Affiche l'état d'erreur.`,table:{type:{summary:`boolean`},defaultValue:{summary:`false`}}},errorMessage:{control:{type:`text`},description:"Message d'erreur affiché sous le sélecteur si `error` est vrai.",table:{type:{summary:`string`}}},label:{control:{type:`text`},description:`Libellé visible au-dessus du sélecteur.`,table:{type:{summary:`string`}}},hint:{control:{type:`text`},description:`Aide affichée sous le libellé, dont elle fait partie et qui la porte dans le nom accessible.`,table:{type:{summary:`string`}}},required:{control:{type:`boolean`},description:`Annonce le sélecteur comme obligatoire aux technologies d'assistance.`,table:{type:{summary:`boolean`},defaultValue:{summary:`false`}}},class:{control:!1,table:{disable:!0}},style:{control:!1,table:{disable:!0}},key:{control:!1,table:{disable:!0}},ref:{control:!1,table:{disable:!0}},ref_for:{control:!1,table:{disable:!0}},ref_key:{control:!1,table:{disable:!0}}},args:{options:o,placeholder:`Sélectionner…`,size:`md`,disabled:!1,error:!1,label:`Libellé sélecteur`},render:e=>({components:{CspSelect:a},setup(){let t=r(e.modelValue??``);return n(()=>e.modelValue,e=>{t.value=e??``}),{args:e,value:t}},template:`
      <StoryExamples narrow>
        <CspSelect v-bind="args" v-model="value" />
      </StoryExamples>
    `})},c=[`sm`,`md`,`lg`],l={name:`Par défaut`},u={name:`Tailles`,render:e=>({components:{CspSelect:a},setup(){return{args:e,sizes:c,options:o}},template:`
      <StoryExamples narrow>
        <StoryExample v-for="s in sizes" :key="s" :label="s">
          <CspSelect v-bind="args" :size="s" :options="options" />
        </StoryExample>
      </StoryExamples>
    `}),parameters:{controls:{disable:!0}}},d={name:`États`,render:()=>({components:{CspSelect:a},setup(){return{options:o}},template:`
      <StoryExamples narrow>
        <StoryExample label="Par défaut">
          <CspSelect label="Libellé sélecteur" :options="options" placeholder="Sélectionner…" />
        </StoryExample>
        <StoryExample label="Sélecteur avec valeur sélectionnée">
          <CspSelect label="Libellé sélecteur" :options="options" model-value="option-1" />
        </StoryExample>
        <StoryExample label="Désactivé">
          <CspSelect label="Libellé sélecteur" :options="options" placeholder="Désactivé" :disabled="true" />
        </StoryExample>
        <StoryExample label="Obligatoire, avec aide">
          <CspSelect
            label="Libellé sélecteur"
            hint="Texte d'aide du sélecteur."
            :options="options"
            :required="true"
            placeholder="Sélectionner…"
          />
        </StoryExample>
        <StoryExample label="Erreur">
          <CspSelect
            label="Libellé sélecteur"
            :options="options"
            :error="true"
            error-message="Ce champ est requis."
            placeholder="Sélectionner…"
          />
        </StoryExample>
      </StoryExamples>
    `}),parameters:{controls:{disable:!0}}},f=[`Default`,`Sizes`,`States`],l.parameters={...l.parameters,docs:{...l.parameters?.docs,source:{originalSource:`{
  name: 'Par défaut'
}`,...l.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  name: 'Tailles',
  render: (args: CspSelectProps) => ({
    components: {
      CspSelect
    },
    setup() {
      return {
        args,
        sizes: SIZES,
        options: DEMO_OPTIONS
      };
    },
    template: \`
      <StoryExamples narrow>
        <StoryExample v-for="s in sizes" :key="s" :label="s">
          <CspSelect v-bind="args" :size="s" :options="options" />
        </StoryExample>
      </StoryExamples>
    \`
  }),
  parameters: {
    controls: {
      disable: true
    }
  }
}`,...u.parameters?.docs?.source}}},d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  name: 'États',
  render: () => ({
    components: {
      CspSelect
    },
    setup() {
      return {
        options: DEMO_OPTIONS
      };
    },
    template: \`
      <StoryExamples narrow>
        <StoryExample label="Par défaut">
          <CspSelect label="Libellé sélecteur" :options="options" placeholder="Sélectionner…" />
        </StoryExample>
        <StoryExample label="Sélecteur avec valeur sélectionnée">
          <CspSelect label="Libellé sélecteur" :options="options" model-value="option-1" />
        </StoryExample>
        <StoryExample label="Désactivé">
          <CspSelect label="Libellé sélecteur" :options="options" placeholder="Désactivé" :disabled="true" />
        </StoryExample>
        <StoryExample label="Obligatoire, avec aide">
          <CspSelect
            label="Libellé sélecteur"
            hint="Texte d'aide du sélecteur."
            :options="options"
            :required="true"
            placeholder="Sélectionner…"
          />
        </StoryExample>
        <StoryExample label="Erreur">
          <CspSelect
            label="Libellé sélecteur"
            :options="options"
            :error="true"
            error-message="Ce champ est requis."
            placeholder="Sélectionner…"
          />
        </StoryExample>
      </StoryExamples>
    \`
  }),
  parameters: {
    controls: {
      disable: true
    }
  }
}`,...d.parameters?.docs?.source}}}})))()}p();export{l as Default,u as Sizes,d as States,f as __namedExportsOrder,s as default};