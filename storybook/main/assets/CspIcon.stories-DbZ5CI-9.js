import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{n as t,t as n}from"./CspIcon-B2lTRSH8.js";import{n as r,t as i}from"./TokenSample-BxO9OUlx.js";var a,o,s,c,l,u,d;function f(){return(f=e((()=>{t(),r(),a={title:`Éléments/Génériques/CspIcon`,component:n,tags:[`autodocs`],parameters:{controls:{include:[`name`,`size`]},docs:{description:{component:"Wrapper générique d'icône Iconify. La couleur de l'icône hérite de `currentColor` (stylez-la via CSS sur le parent ou sur l'icône elle-même)."}}},argTypes:{name:{control:{type:`text`},description:`Nom de l'icône Iconify.`,table:{type:{summary:`string`}}},size:{control:{type:`text`},description:`Taille de l'icône. Accepte un nombre (pixels) ou n'importe quelle taille CSS valide.`,table:{type:{summary:`number | string`},defaultValue:{summary:`16`}}},default:{control:!1,table:{disable:!0}},class:{control:!1,table:{disable:!0}},style:{control:!1,table:{disable:!0}},key:{control:!1,table:{disable:!0}},ref:{control:!1,table:{disable:!0}},ref_for:{control:!1,table:{disable:!0}},ref_key:{control:!1,table:{disable:!0}}},args:{name:`ri:add-line`,size:16},render:e=>({components:{CspIcon:n},setup(){return{args:e}},template:`<CspIcon v-bind="args" />`})},o={args:{name:`ri:add-line`,size:24}},s={render:()=>({components:{CspIcon:n},setup(){return{sizes:[12,16,20,24,32]}},template:`
      <StoryExamples direction="row">
        <StoryExample v-for="s in sizes" :key="s" :label="s + 'px'">
          <CspIcon name="ri:add-line" :size="s" />
        </StoryExample>
      </StoryExamples>
    `}),parameters:{controls:{disable:!0}}},c={render:()=>({components:{CspIcon:n,TokenSample:i},setup(){return{tokens:[`--text-action-high-blue-france`,`--text-default-success`,`--text-default-error`]}},template:`
      <StoryExamples direction="row">
        <TokenSample v-for="token in tokens" :key="token" :token="token" property="color">
          <CspIcon name="ri:add-line" :size="24" />
        </TokenSample>
      </StoryExamples>
    `}),parameters:{controls:{disable:!0}}},l=[`ri:add-line`,`ri:close-line`,`ri:check-line`,`ri:search-line`,`ri:user-line`,`ri:mail-line`,`ri:calendar-line`,`ri:edit-line`,`ri:delete-bin-line`,`ri:more-2-fill`,`ri:arrow-right-line`,`ri:settings-3-line`,`ri:notification-3-line`,`ri:eye-line`,`ri:price-tag-3-line`],u={render:()=>({components:{CspIcon:n},setup(){return{icons:l}},template:`
      <StoryExamples direction="row">
        <StoryExample v-for="icon in icons" :key="icon" :label="icon">
          <CspIcon :name="icon" :size="24" />
        </StoryExample>
      </StoryExamples>
    `}),parameters:{controls:{disable:!0}}},d=[`Default`,`Sizes`,`Colors`,`Sample`],o.parameters={...o.parameters,docs:{...o.parameters?.docs,source:{originalSource:`{
  args: {
    name: 'ri:add-line',
    size: 24
  }
}`,...o.parameters?.docs?.source}}},s.parameters={...s.parameters,docs:{...s.parameters?.docs,source:{originalSource:`{
  render: () => ({
    components: {
      CspIcon
    },
    setup() {
      return {
        sizes: [12, 16, 20, 24, 32]
      };
    },
    template: \`
      <StoryExamples direction="row">
        <StoryExample v-for="s in sizes" :key="s" :label="s + 'px'">
          <CspIcon name="ri:add-line" :size="s" />
        </StoryExample>
      </StoryExamples>
    \`
  }),
  parameters: {
    controls: {
      disable: true
    }
  }
}`,...s.parameters?.docs?.source}}},c.parameters={...c.parameters,docs:{...c.parameters?.docs,source:{originalSource:`{
  render: () => ({
    components: {
      CspIcon,
      TokenSample
    },
    setup() {
      return {
        tokens: ['--text-action-high-blue-france', '--text-default-success', '--text-default-error']
      };
    },
    template: \`
      <StoryExamples direction="row">
        <TokenSample v-for="token in tokens" :key="token" :token="token" property="color">
          <CspIcon name="ri:add-line" :size="24" />
        </TokenSample>
      </StoryExamples>
    \`
  }),
  parameters: {
    controls: {
      disable: true
    }
  }
}`,...c.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  render: () => ({
    components: {
      CspIcon
    },
    setup() {
      return {
        icons: SAMPLE_ICONS
      };
    },
    template: \`
      <StoryExamples direction="row">
        <StoryExample v-for="icon in icons" :key="icon" :label="icon">
          <CspIcon :name="icon" :size="24" />
        </StoryExample>
      </StoryExamples>
    \`
  }),
  parameters: {
    controls: {
      disable: true
    }
  }
}`,...u.parameters?.docs?.source}}}})))()}f();export{c as Colors,o as Default,u as Sample,s as Sizes,d as __namedExportsOrder,a as default};