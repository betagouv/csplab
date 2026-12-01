import{n as e}from"./rolldown-runtime-sJBDdmOt.js";import{bt as t,t as n}from"./vue.esm-bundler-Dd3q7Z8b.js";import{n as r,t as i}from"./CspCheckbox-DV2hRdn2.js";import{n as a,t as o}from"./CspButton-0bXO2IAB.js";import{n as s,t as c}from"./CspCard-CDHZsGds.js";var l,u,d,f,p,m,h,g,_,v,y,b;function x(){return(x=e((()=>{n(),a(),s(),r(),l={title:`Éléments/Génériques/CspCard`,component:c,tags:[`autodocs`],parameters:{controls:{include:[`variant`,`size`,`as`,`title`,`titleAs`,`description`,`href`]},docs:{description:{component:`Carte générique pour présenter du contenu avec un titre, une description et des actions associées.`}}},argTypes:{variant:{control:{type:`radio`},options:[`default`,`alt`],description:`Style visuel.`,table:{type:{summary:`default | alt`},defaultValue:{summary:`default`}}},size:{control:{type:`radio`},options:[`sm`,`md`,`lg`],description:`Taille de la carte : ajuste padding, interlignes et typographie.`,table:{type:{summary:`sm | md | lg`},defaultValue:{summary:`md`}}},as:{control:{type:`radio`},options:[`article`,`section`,`div`],description:`Élément racine rendu.`,table:{type:{summary:`string`},defaultValue:{summary:`article`}}},title:{control:{type:`text`},description:"Titre de la carte. Surclassé par le slot `title`.",table:{type:{summary:`string | null`},defaultValue:{summary:`null`}}},titleAs:{control:{type:`radio`},options:[`h2`,`h3`,`h4`,`h5`,`h6`],description:`Niveau de titre rendu (accessibilité).`,table:{type:{summary:`h2 | h3 | h4 | h5 | h6`},defaultValue:{summary:`h3`}}},description:{control:{type:`text`},description:"Description de la carte. Surclassée par le slot `description`.",table:{type:{summary:`string | null`},defaultValue:{summary:`null`}}},href:{control:{type:`text`},description:`Active le motif « carte cliquable » : le titre devient un lien couvrant toute la carte.`,table:{type:{summary:`string`}}},default:{control:!1,table:{disable:!0}},start:{control:!1,table:{disable:!0}},end:{control:!1,table:{disable:!0}},footer:{control:!1,table:{disable:!0}},class:{control:!1,table:{disable:!0}},style:{control:!1,table:{disable:!0}},key:{control:!1,table:{disable:!0}},ref:{control:!1,table:{disable:!0}},ref_for:{control:!1,table:{disable:!0}},ref_key:{control:!1,table:{disable:!0}}},args:{variant:`default`,size:`md`,as:`article`,title:`Titre de la carte`,titleAs:`h3`,description:`Description courte qui précise le contenu de la carte.`,href:void 0},render:e=>({components:{CspButton:o,CspCard:c},setup(){return{args:e}},template:`
      <div class="max-w-xl">
        <CspCard v-bind="args">
          <p>Contenu principal de la carte, placé dans le slot par défaut.</p>

          <template #footer>
            <CspButton label="Action" variant="primary" />
            <CspButton label="Secondaire" variant="secondary" />
          </template>
        </CspCard>
      </div>
    `})},u=[`default`,`alt`],d=[`sm`,`md`,`lg`],f={},p={render:e=>({components:{CspCard:c},setup(){return{args:e}},template:`
      <div class="max-w-xl">
        <CspCard v-bind="args" />
      </div>
    `})},m={args:{title:`Libellé du lien`,description:`Description courte de la carte cliquable.`,href:`#`},render:e=>({components:{CspCard:c},setup(){return{args:e}},template:`
      <div class="max-w-xl">
        <CspCard v-bind="args">
          <p>La carte entière est cliquable : titre bleu et flèche signalent l'interactivité.</p>
        </CspCard>
      </div>
    `})},h={render:e=>({components:{CspCard:c},setup(){return{args:e}},template:`
      <div class="max-w-xl">
        <CspCard v-bind="args">
          <template #start>
            <!-- Placeholder : remplacer par de futurs CspTag / CspBadge -->
            <span class="csp-card-story-placeholder">Tag</span>
            <span class="csp-card-story-placeholder">Badge</span>
          </template>

          <p>Corps de la carte décrivant le contenu principal.</p>

          <template #end>
            <!-- Placeholder : informations méta (date, lieu, durée…) -->
            <span>Information méta</span>
          </template>
        </CspCard>
      </div>

      <style>
        .csp-card-story-placeholder {
          display: inline-flex;
          align-items: center;
          padding: 0.125rem 0.5rem;
          border-radius: var(--csp-badge-radius);
          font-size: 0.75rem;
          background-color: var(--background-alt-blue-france);
          color: var(--text-action-high-blue-france);
        }
      </style>
    `})},g={parameters:{docs:{description:{story:"Le slot `title-start` place un contrôle avant le titre, hors de l'élément de titre : le titre seul nomme la carte."}}},render:e=>({components:{CspCard:c,CspCheckbox:i},setup(){return{args:e,selected:t(!1)}},template:`
      <div class="max-w-xl">
        <CspCard v-bind="args">
          <template #title-start>
            <CspCheckbox
              v-model="selected"
              variant="checkbox-only"
              size="sm"
              label="Sélectionner la carte"
            />
          </template>

          <p>Corps de la carte décrivant le contenu principal.</p>
        </CspCard>
      </div>
    `})},_={render:e=>({components:{CspButton:o,CspCard:c},setup(){return{args:e}},template:`
      <div class="max-w-xl">
        <CspCard v-bind="args" :title="null" :description="null">
          <template #title>
            Titre via slot
          </template>
          <template #description>
            Description via slot, pouvant contenir du <strong>balisage</strong>.
          </template>

          <p>Corps de la carte libre.</p>

          <template #footer>
            <CspButton label="Libellé" variant="primary" />
          </template>
        </CspCard>
      </div>
    `})},v={render:e=>({components:{CspCard:c},setup(){return{variants:u,args:e}},template:`
      <div class="flex flex-col gap-6 max-w-xl">
        <CspCard
          v-for="v in variants"
          :key="v"
          v-bind="args"
          :variant="v"
          :title="v"
          description="Contenu de démonstration."
        />
      </div>
    `})},y={render:e=>({components:{CspCard:c},setup(){return{sizes:d,args:e}},template:`
      <div class="flex flex-col gap-6 max-w-xl">
        <CspCard
          v-for="s in sizes"
          :key="s"
          v-bind="args"
          :size="s"
          :title="'size: ' + s"
          description="Contenu de démonstration."
        />
      </div>
    `})},b=[`Default`,`TitleAndDescription`,`WithLink`,`WithStartAndEnd`,`WithTitleStart`,`Composition`,`Variants`,`Sizes`],f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{}`,...f.parameters?.docs?.source}}},p.parameters={...p.parameters,docs:{...p.parameters?.docs,source:{originalSource:`{
  render: (args: CspCardProps) => ({
    components: {
      CspCard
    },
    setup() {
      return {
        args
      };
    },
    template: \`
      <div class="max-w-xl">
        <CspCard v-bind="args" />
      </div>
    \`
  })
}`,...p.parameters?.docs?.source}}},m.parameters={...m.parameters,docs:{...m.parameters?.docs,source:{originalSource:`{
  args: {
    title: 'Libellé du lien',
    description: 'Description courte de la carte cliquable.',
    href: '#'
  },
  render: (args: CspCardProps) => ({
    components: {
      CspCard
    },
    setup() {
      return {
        args
      };
    },
    template: \`
      <div class="max-w-xl">
        <CspCard v-bind="args">
          <p>La carte entière est cliquable : titre bleu et flèche signalent l'interactivité.</p>
        </CspCard>
      </div>
    \`
  })
}`,...m.parameters?.docs?.source}}},h.parameters={...h.parameters,docs:{...h.parameters?.docs,source:{originalSource:`{
  render: (args: CspCardProps) => ({
    components: {
      CspCard
    },
    setup() {
      return {
        args
      };
    },
    template: \`
      <div class="max-w-xl">
        <CspCard v-bind="args">
          <template #start>
            <!-- Placeholder : remplacer par de futurs CspTag / CspBadge -->
            <span class="csp-card-story-placeholder">Tag</span>
            <span class="csp-card-story-placeholder">Badge</span>
          </template>

          <p>Corps de la carte décrivant le contenu principal.</p>

          <template #end>
            <!-- Placeholder : informations méta (date, lieu, durée…) -->
            <span>Information méta</span>
          </template>
        </CspCard>
      </div>

      <style>
        .csp-card-story-placeholder {
          display: inline-flex;
          align-items: center;
          padding: 0.125rem 0.5rem;
          border-radius: var(--csp-badge-radius);
          font-size: 0.75rem;
          background-color: var(--background-alt-blue-france);
          color: var(--text-action-high-blue-france);
        }
      </style>
    \`
  })
}`,...h.parameters?.docs?.source}}},g.parameters={...g.parameters,docs:{...g.parameters?.docs,source:{originalSource:`{
  parameters: {
    docs: {
      description: {
        story: 'Le slot \`title-start\` place un contrôle avant le titre, hors de l\\'élément de titre : le titre seul nomme la carte.'
      }
    }
  },
  render: (args: CspCardProps) => ({
    components: {
      CspCard,
      CspCheckbox
    },
    setup() {
      const selected = ref(false);
      return {
        args,
        selected
      };
    },
    template: \`
      <div class="max-w-xl">
        <CspCard v-bind="args">
          <template #title-start>
            <CspCheckbox
              v-model="selected"
              variant="checkbox-only"
              size="sm"
              label="Sélectionner la carte"
            />
          </template>

          <p>Corps de la carte décrivant le contenu principal.</p>
        </CspCard>
      </div>
    \`
  })
}`,...g.parameters?.docs?.source}}},_.parameters={..._.parameters,docs:{..._.parameters?.docs,source:{originalSource:`{
  render: (args: CspCardProps) => ({
    components: {
      CspButton,
      CspCard
    },
    setup() {
      return {
        args
      };
    },
    template: \`
      <div class="max-w-xl">
        <CspCard v-bind="args" :title="null" :description="null">
          <template #title>
            Titre via slot
          </template>
          <template #description>
            Description via slot, pouvant contenir du <strong>balisage</strong>.
          </template>

          <p>Corps de la carte libre.</p>

          <template #footer>
            <CspButton label="Libellé" variant="primary" />
          </template>
        </CspCard>
      </div>
    \`
  })
}`,..._.parameters?.docs?.source}}},v.parameters={...v.parameters,docs:{...v.parameters?.docs,source:{originalSource:`{
  render: (args: CspCardProps) => ({
    components: {
      CspCard
    },
    setup() {
      return {
        variants: VARIANTS,
        args
      };
    },
    template: \`
      <div class="flex flex-col gap-6 max-w-xl">
        <CspCard
          v-for="v in variants"
          :key="v"
          v-bind="args"
          :variant="v"
          :title="v"
          description="Contenu de démonstration."
        />
      </div>
    \`
  })
}`,...v.parameters?.docs?.source}}},y.parameters={...y.parameters,docs:{...y.parameters?.docs,source:{originalSource:`{
  render: (args: CspCardProps) => ({
    components: {
      CspCard
    },
    setup() {
      return {
        sizes: SIZES,
        args
      };
    },
    template: \`
      <div class="flex flex-col gap-6 max-w-xl">
        <CspCard
          v-for="s in sizes"
          :key="s"
          v-bind="args"
          :size="s"
          :title="'size: ' + s"
          description="Contenu de démonstration."
        />
      </div>
    \`
  })
}`,...y.parameters?.docs?.source}}}})))()}x();export{_ as Composition,f as Default,y as Sizes,p as TitleAndDescription,v as Variants,m as WithLink,h as WithStartAndEnd,g as WithTitleStart,b as __namedExportsOrder,l as default};