import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{n as t,t as n}from"./CspBadge-Bmr1cSax.js";import{n as r,t as i}from"./CspTag-ChA5aOuS.js";import{n as a,t as o}from"./CspButton-rdsTDVLn.js";import{n as s,t as c}from"./CspCard-K3l3F9fZ.js";var l,u,d,f,p,m,h,g,_,v,y;function b(){return(b=e((()=>{t(),a(),s(),r(),l={title:`Éléments/Génériques/CspCard`,component:c,tags:[`autodocs`],parameters:{controls:{include:[`variant`,`size`,`as`,`title`,`titleAs`,`description`,`href`]},docs:{description:{component:`Carte générique pour présenter du contenu avec un titre, une description et des actions associées.`}}},argTypes:{variant:{control:{type:`radio`},options:[`default`,`alt`],description:`Style visuel.`,table:{type:{summary:`default | alt`},defaultValue:{summary:`default`}}},size:{control:{type:`radio`},options:[`sm`,`md`,`lg`],description:`Taille de la carte : ajuste padding, interlignes et typographie.`,table:{type:{summary:`sm | md | lg`},defaultValue:{summary:`md`}}},as:{control:{type:`radio`},options:[`article`,`section`,`div`],description:`Élément racine rendu.`,table:{type:{summary:`string`},defaultValue:{summary:`article`}}},title:{control:{type:`text`},description:"Titre de la carte. Surclassé par le slot `title`.",table:{type:{summary:`string | null`},defaultValue:{summary:`null`}}},titleAs:{control:{type:`radio`},options:[`h2`,`h3`,`h4`,`h5`,`h6`],description:`Niveau de titre rendu (accessibilité).`,table:{type:{summary:`h2 | h3 | h4 | h5 | h6`},defaultValue:{summary:`h3`}}},description:{control:{type:`text`},description:"Description de la carte. Surclassée par le slot `description`.",table:{type:{summary:`string | null`},defaultValue:{summary:`null`}}},href:{control:{type:`text`},description:`Active le motif « carte cliquable » : le titre devient un lien couvrant toute la carte.`,table:{type:{summary:`string`}}},default:{control:!1,table:{disable:!0}},start:{control:!1,table:{disable:!0}},end:{control:!1,table:{disable:!0}},footer:{control:!1,table:{disable:!0}},class:{control:!1,table:{disable:!0}},style:{control:!1,table:{disable:!0}},key:{control:!1,table:{disable:!0}},ref:{control:!1,table:{disable:!0}},ref_for:{control:!1,table:{disable:!0}},ref_key:{control:!1,table:{disable:!0}}},args:{variant:`default`,size:`md`,as:`article`,title:`Titre de la carte`,titleAs:`h3`,description:`Description courte qui précise le contenu de la carte.`,href:void 0},render:e=>({components:{CspButton:o,CspCard:c},setup(){return{args:e}},template:`
      <StoryExamples narrow>
        <CspCard v-bind="args">
          <p>Contenu principal de la carte, placé dans le slot par défaut.</p>

          <template #footer>
            <CspButton label="Action" variant="primary" />
            <CspButton label="Secondaire" variant="secondary" />
          </template>
        </CspCard>
      </StoryExamples>
    `})},u=[`default`,`alt`],d=[`sm`,`md`,`lg`],f={},p={render:e=>({components:{CspCard:c},setup(){return{args:e}},template:`
      <StoryExamples narrow>
        <CspCard v-bind="args" />
      </StoryExamples>
    `})},m={args:{title:`Libellé du lien`,description:`Description courte de la carte cliquable.`,href:`#`},render:e=>({components:{CspCard:c},setup(){return{args:e}},template:`
      <StoryExamples narrow>
        <CspCard v-bind="args">
          <p>La carte entière est cliquable : titre bleu et flèche signalent l'interactivité.</p>
        </CspCard>
      </StoryExamples>
    `})},h={render:e=>({components:{CspBadge:n,CspCard:c,CspTag:i},setup(){return{args:e}},template:`
      <StoryExamples narrow>
        <CspCard v-bind="args">
          <template #start>
            <CspTag label="Étiquette" />
            <CspBadge label="Statut" />
          </template>

          <p>Corps de la carte décrivant le contenu principal.</p>

          <template #end>
            <span>Information méta</span>
          </template>
        </CspCard>
      </StoryExamples>
    `})},g={render:e=>({components:{CspButton:o,CspCard:c},setup(){return{args:e}},template:`
      <StoryExamples narrow>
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
      </StoryExamples>
    `})},_={render:e=>({components:{CspCard:c},setup(){return{variants:u,args:e}},template:`
      <StoryExamples narrow>
        <CspCard
          v-for="v in variants"
          :key="v"
          v-bind="args"
          :variant="v"
          :title="v"
          description="Contenu de démonstration."
        />
      </StoryExamples>
    `})},v={render:e=>({components:{CspCard:c},setup(){return{sizes:d,args:e}},template:`
      <StoryExamples narrow>
        <CspCard
          v-for="s in sizes"
          :key="s"
          v-bind="args"
          :size="s"
          :title="'size: ' + s"
          description="Contenu de démonstration."
        />
      </StoryExamples>
    `})},y=[`Default`,`TitleAndDescription`,`WithLink`,`WithStartAndEnd`,`Composition`,`Variants`,`Sizes`],f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{}`,...f.parameters?.docs?.source}}},p.parameters={...p.parameters,docs:{...p.parameters?.docs,source:{originalSource:`{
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
      <StoryExamples narrow>
        <CspCard v-bind="args" />
      </StoryExamples>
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
      <StoryExamples narrow>
        <CspCard v-bind="args">
          <p>La carte entière est cliquable : titre bleu et flèche signalent l'interactivité.</p>
        </CspCard>
      </StoryExamples>
    \`
  })
}`,...m.parameters?.docs?.source}}},h.parameters={...h.parameters,docs:{...h.parameters?.docs,source:{originalSource:`{
  render: (args: CspCardProps) => ({
    components: {
      CspBadge,
      CspCard,
      CspTag
    },
    setup() {
      return {
        args
      };
    },
    template: \`
      <StoryExamples narrow>
        <CspCard v-bind="args">
          <template #start>
            <CspTag label="Étiquette" />
            <CspBadge label="Statut" />
          </template>

          <p>Corps de la carte décrivant le contenu principal.</p>

          <template #end>
            <span>Information méta</span>
          </template>
        </CspCard>
      </StoryExamples>
    \`
  })
}`,...h.parameters?.docs?.source}}},g.parameters={...g.parameters,docs:{...g.parameters?.docs,source:{originalSource:`{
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
      <StoryExamples narrow>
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
      </StoryExamples>
    \`
  })
}`,...g.parameters?.docs?.source}}},_.parameters={..._.parameters,docs:{..._.parameters?.docs,source:{originalSource:`{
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
      <StoryExamples narrow>
        <CspCard
          v-for="v in variants"
          :key="v"
          v-bind="args"
          :variant="v"
          :title="v"
          description="Contenu de démonstration."
        />
      </StoryExamples>
    \`
  })
}`,..._.parameters?.docs?.source}}},v.parameters={...v.parameters,docs:{...v.parameters?.docs,source:{originalSource:`{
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
      <StoryExamples narrow>
        <CspCard
          v-for="s in sizes"
          :key="s"
          v-bind="args"
          :size="s"
          :title="'size: ' + s"
          description="Contenu de démonstration."
        />
      </StoryExamples>
    \`
  })
}`,...v.parameters?.docs?.source}}}})))()}b();export{g as Composition,f as Default,v as Sizes,p as TitleAndDescription,_ as Variants,m as WithLink,h as WithStartAndEnd,y as __namedExportsOrder,l as default};