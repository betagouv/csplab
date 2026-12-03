import{n as e}from"./rolldown-runtime-sJBDdmOt.js";import{Mt as t,ht as n,p as r}from"./iframe-C3ZJXTIX.js";import{n as i,t as a}from"./CspSwitch-YPwBGYzI.js";var o,s,c,l,u,d,f;function p(){return(p=e((()=>{r(),i(),o={title:`Éléments/Génériques/CspSwitch`,component:a,tags:[`autodocs`],parameters:{controls:{include:[`modelValue`,`label`,`size`,`disabled`,`name`,`id`,`error`]},docs:{description:{component:`Bascule activé/désactivé`}}},argTypes:{modelValue:{control:{type:`boolean`},description:`État activé/désactivé (v-model).`,table:{type:{summary:`boolean`}}},label:{control:{type:`text`},description:`Libellé visible associé à la bascule.`,table:{type:{summary:`string`}}},disabled:{control:{type:`boolean`},description:`Désactive la bascule.`,table:{type:{summary:`boolean`},defaultValue:{summary:`false`}}},name:{control:{type:`text`},description:"Attribut `name` pour la soumission de formulaire.",table:{type:{summary:`string`}}},id:{control:{type:`text`},description:"Attribut `id` du bouton bascule.",table:{type:{summary:`string`}}},error:{control:{type:`boolean`},description:`Affiche la bascule en état d'erreur.`,table:{type:{summary:`boolean`},defaultValue:{summary:`false`}}},size:{control:{type:`radio`},options:[`sm`,`md`,`lg`],description:`Taille de la bascule.`,table:{type:{summary:`'sm' | 'md' | 'lg'`},defaultValue:{summary:`'md'`}}},class:{control:!1,table:{disable:!0}},style:{control:!1,table:{disable:!0}},key:{control:!1,table:{disable:!0}},ref:{control:!1,table:{disable:!0}},ref_for:{control:!1,table:{disable:!0}},ref_key:{control:!1,table:{disable:!0}}},args:{modelValue:!1,label:`Libellé de la bascule`,disabled:!1,name:void 0,id:void 0,size:`md`,error:!1},render:e=>({components:{CspSwitch:a},setup(){let r=t(!!e.modelValue);return n(()=>e.modelValue,e=>{r.value=!!e}),{args:e,value:r}},template:`
      <CspSwitch v-bind="args" v-model="value" />
    `})},s={},c={args:{disabled:!0}},l={args:{error:!0}},u={render:()=>({components:{CspSwitch:a},setup(){return{unchecked:t(!1),checked:t(!0)}},template:`
      <div style="display: flex; flex-direction: column; gap: 1rem;">
        <CspSwitch v-model="unchecked" label="Non activé" />
        <CspSwitch v-model="checked" label="Activé" />
        <CspSwitch :model-value="false" :disabled="true" label="Non modifiable" />
        <CspSwitch :model-value="true" :disabled="true" label="Non modifiable activé" />
        <CspSwitch :model-value="false" :error="true" label="Erreur" />
        <CspSwitch :model-value="true" :error="true" label="Erreur activé" />
      </div>
    `}),parameters:{controls:{disable:!0}}},d={render:()=>({components:{CspSwitch:a},setup(){return{a:t(!0),b:t(!0),c:t(!0)}},template:`
      <div style="display: flex; gap: 3rem; align-items: flex-start;">
        <div style="display: flex; flex-direction: column; gap: 0.5rem;">
          <span style="font-size: 0.75rem; color: var(--text-mention-grey);">sm</span>
          <CspSwitch v-model="a" label="Option" size="sm" />
        </div>
        <div style="display: flex; flex-direction: column; gap: 0.5rem;">
          <span style="font-size: 0.75rem; color: var(--text-mention-grey);">md</span>
          <CspSwitch v-model="b" label="Option" size="md" />
        </div>
        <div style="display: flex; flex-direction: column; gap: 0.5rem;">
          <span style="font-size: 0.75rem; color: var(--text-mention-grey);">lg</span>
          <CspSwitch v-model="c" label="Option" size="lg" />
        </div>
      </div>
    `}),parameters:{controls:{disable:!0}}},f=[`Default`,`Disabled`,`WithError`,`States`,`Sizes`],s.parameters={...s.parameters,docs:{...s.parameters?.docs,source:{originalSource:`{}`,...s.parameters?.docs?.source}}},c.parameters={...c.parameters,docs:{...c.parameters?.docs,source:{originalSource:`{
  args: {
    disabled: true
  }
}`,...c.parameters?.docs?.source}}},l.parameters={...l.parameters,docs:{...l.parameters?.docs,source:{originalSource:`{
  args: {
    error: true
  }
}`,...l.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  render: () => ({
    components: {
      CspSwitch
    },
    setup() {
      const unchecked = ref(false);
      const checked = ref(true);
      return {
        unchecked,
        checked
      };
    },
    template: \`
      <div style="display: flex; flex-direction: column; gap: 1rem;">
        <CspSwitch v-model="unchecked" label="Non activé" />
        <CspSwitch v-model="checked" label="Activé" />
        <CspSwitch :model-value="false" :disabled="true" label="Non modifiable" />
        <CspSwitch :model-value="true" :disabled="true" label="Non modifiable activé" />
        <CspSwitch :model-value="false" :error="true" label="Erreur" />
        <CspSwitch :model-value="true" :error="true" label="Erreur activé" />
      </div>
    \`
  }),
  parameters: {
    controls: {
      disable: true
    }
  }
}`,...u.parameters?.docs?.source}}},d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  render: () => ({
    components: {
      CspSwitch
    },
    setup() {
      const a = ref(true);
      const b = ref(true);
      const c = ref(true);
      return {
        a,
        b,
        c
      };
    },
    template: \`
      <div style="display: flex; gap: 3rem; align-items: flex-start;">
        <div style="display: flex; flex-direction: column; gap: 0.5rem;">
          <span style="font-size: 0.75rem; color: var(--text-mention-grey);">sm</span>
          <CspSwitch v-model="a" label="Option" size="sm" />
        </div>
        <div style="display: flex; flex-direction: column; gap: 0.5rem;">
          <span style="font-size: 0.75rem; color: var(--text-mention-grey);">md</span>
          <CspSwitch v-model="b" label="Option" size="md" />
        </div>
        <div style="display: flex; flex-direction: column; gap: 0.5rem;">
          <span style="font-size: 0.75rem; color: var(--text-mention-grey);">lg</span>
          <CspSwitch v-model="c" label="Option" size="lg" />
        </div>
      </div>
    \`
  }),
  parameters: {
    controls: {
      disable: true
    }
  }
}`,...d.parameters?.docs?.source}}}})))()}p();export{s as Default,c as Disabled,d as Sizes,u as States,l as WithError,f as __namedExportsOrder,o as default};