import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{n as t,t as n}from"./CspSeparator-BabYo-TG.js";var r,i,a,o,s,c,l,u,d;function f(){return(f=e((()=>{t(),r={title:`Éléments/Génériques/CspSeparator`,component:n,tags:[`autodocs`],parameters:{controls:{include:[`orientation`,`size`,`variant`,`decorative`]},docs:{description:{component:`Séparateur visuel ou sémantique pour diviser le contenu. Basé sur Reka UI Separator.`}}},argTypes:{orientation:{control:{type:`radio`},options:[`horizontal`,`vertical`],description:`Orientation du séparateur.`,table:{type:{summary:`horizontal | vertical`},defaultValue:{summary:`horizontal`}}},size:{control:{type:`radio`},options:[`sm`,`md`,`lg`],description:`Taille (épaisseur) du séparateur.`,table:{type:{summary:`sm | md | lg`},defaultValue:{summary:`md`}}},variant:{control:{type:`radio`},options:[`default`,`subtle`,`strong`],description:`Variante visuelle du séparateur.`,table:{type:{summary:`default | subtle | strong`},defaultValue:{summary:`default`}}},decorative:{control:{type:`boolean`},description:`Si activé, le séparateur est purement décoratif et retiré de l'arbre d'accessibilité.`,table:{type:{summary:`boolean`},defaultValue:{summary:`false`}}},class:{control:!1,table:{disable:!0}},style:{control:!1,table:{disable:!0}},key:{control:!1,table:{disable:!0}},ref:{control:!1,table:{disable:!0}},ref_for:{control:!1,table:{disable:!0}},ref_key:{control:!1,table:{disable:!0}}},args:{orientation:`horizontal`,size:`md`,variant:`default`,decorative:!1},render:e=>({components:{CspSeparator:n},setup(){return{args:e}},template:`<CspSeparator v-bind="args" />`})},i=[`default`,`subtle`,`strong`],a=[`sm`,`md`,`lg`],o={args:{orientation:`horizontal`}},s={render:e=>({components:{CspSeparator:n},setup(){return{variants:i,args:e}},template:`
      <StoryExamples narrow>
        <StoryExample v-for="v in variants" :key="v" :label="v">
          <CspSeparator v-bind="args" :variant="v" orientation="horizontal" />
        </StoryExample>
      </StoryExamples>
    `})},c={render:e=>({components:{CspSeparator:n},setup(){return{variants:i,args:e}},template:`
      <StoryExamples>
        <StoryExample v-for="v in variants" :key="v" :label="v">
          <StoryExamples direction="row">
            <span>Élément 1</span>
            <CspSeparator v-bind="args" :variant="v" orientation="vertical" />
            <span>Élément 2</span>
          </StoryExamples>
        </StoryExample>
      </StoryExamples>
    `})},l={render:e=>({components:{CspSeparator:n},setup(){return{sizes:a,args:e}},template:`
      <StoryExamples narrow>
        <StoryExample v-for="s in sizes" :key="s" :label="s">
          <CspSeparator v-bind="args" :size="s" orientation="horizontal" />
        </StoryExample>
      </StoryExamples>
    `})},u={render:()=>({components:{CspSeparator:n},template:`
      <StoryExamples narrow>
        <section>
          <h3>Section 1</h3>
          <p>Contenu de la première section.</p>
        </section>
        <CspSeparator />
        <section>
          <h3>Section 2</h3>
          <p>Contenu de la deuxième section.</p>
        </section>
        <CspSeparator variant="subtle" />
        <section>
          <h3>Section 3</h3>
          <p>Contenu de la troisième section.</p>
        </section>
      </StoryExamples>
    `})},d=[`Default`,`Horizontal`,`Vertical`,`Sizes`,`InContext`],o.parameters={...o.parameters,docs:{...o.parameters?.docs,source:{originalSource:`{
  args: {
    orientation: 'horizontal'
  }
}`,...o.parameters?.docs?.source}}},s.parameters={...s.parameters,docs:{...s.parameters?.docs,source:{originalSource:`{
  render: args => ({
    components: {
      CspSeparator
    },
    setup() {
      return {
        variants: VARIANTS,
        args
      };
    },
    template: \`
      <StoryExamples narrow>
        <StoryExample v-for="v in variants" :key="v" :label="v">
          <CspSeparator v-bind="args" :variant="v" orientation="horizontal" />
        </StoryExample>
      </StoryExamples>
    \`
  })
}`,...s.parameters?.docs?.source}}},c.parameters={...c.parameters,docs:{...c.parameters?.docs,source:{originalSource:`{
  render: args => ({
    components: {
      CspSeparator
    },
    setup() {
      return {
        variants: VARIANTS,
        args
      };
    },
    template: \`
      <StoryExamples>
        <StoryExample v-for="v in variants" :key="v" :label="v">
          <StoryExamples direction="row">
            <span>Élément 1</span>
            <CspSeparator v-bind="args" :variant="v" orientation="vertical" />
            <span>Élément 2</span>
          </StoryExamples>
        </StoryExample>
      </StoryExamples>
    \`
  })
}`,...c.parameters?.docs?.source}}},l.parameters={...l.parameters,docs:{...l.parameters?.docs,source:{originalSource:`{
  render: args => ({
    components: {
      CspSeparator
    },
    setup() {
      return {
        sizes: SIZES,
        args
      };
    },
    template: \`
      <StoryExamples narrow>
        <StoryExample v-for="s in sizes" :key="s" :label="s">
          <CspSeparator v-bind="args" :size="s" orientation="horizontal" />
        </StoryExample>
      </StoryExamples>
    \`
  })
}`,...l.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  render: () => ({
    components: {
      CspSeparator
    },
    template: \`
      <StoryExamples narrow>
        <section>
          <h3>Section 1</h3>
          <p>Contenu de la première section.</p>
        </section>
        <CspSeparator />
        <section>
          <h3>Section 2</h3>
          <p>Contenu de la deuxième section.</p>
        </section>
        <CspSeparator variant="subtle" />
        <section>
          <h3>Section 3</h3>
          <p>Contenu de la troisième section.</p>
        </section>
      </StoryExamples>
    \`
  })
}`,...u.parameters?.docs?.source}}}})))()}f();export{o as Default,s as Horizontal,u as InContext,l as Sizes,c as Vertical,d as __namedExportsOrder,r as default};