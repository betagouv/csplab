import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{n as t,t as n}from"./CspCard-CXW6uJKZ.js";import{n as r,t as i}from"./CspPageContainer-DG7Ojjuf.js";var a,o,s;function c(){return(c=e((()=>{t(),r(),a={title:`Compositions/Génériques/CspPageContainer`,component:i,tags:[`autodocs`],parameters:{layout:`fullscreen`,controls:{include:[`width`,`fill`]},docs:{description:{component:"Conteneur de page, sert de référence aux container queries (`@container page`). Voir UIDR-005."}}},argTypes:{width:{control:{type:`select`},options:[`reading`,`wide`,`large`,`full`],description:`Largeur du contenu.`,table:{type:{summary:`'reading' | 'wide' | 'large' | 'full'`},defaultValue:{summary:`'wide'`}}}}},o={name:`Largeurs`,args:{width:`reading`},render:e=>({components:{CspCard:n,CspPageContainer:i},setup(){return{args:e,widths:[`reading`,`wide`,`large`,`full`]}},template:`
      <div>
        <CspPageContainer v-for="width in widths" :key="width" v-bind="args" :width="width">
          <CspCard :title="width" description="Contenu du conteneur." />
        </CspPageContainer>
      </div>
    `})},s=[`Widths`],o.parameters={...o.parameters,docs:{...o.parameters?.docs,source:{originalSource:`{
  name: 'Largeurs',
  args: {
    width: 'reading'
  },
  render: (args: CspPageContainerProps) => ({
    components: {
      CspCard,
      CspPageContainer
    },
    setup() {
      const widths = ['reading', 'wide', 'large', 'full'] as const;
      return {
        args,
        widths
      };
    },
    template: \`
      <div>
        <CspPageContainer v-for="width in widths" :key="width" v-bind="args" :width="width">
          <CspCard :title="width" description="Contenu du conteneur." />
        </CspPageContainer>
      </div>
    \`
  })
}`,...o.parameters?.docs?.source}}}})))()}c();export{o as Widths,s as __namedExportsOrder,a as default};