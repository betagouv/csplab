import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{$ as t,A as n,C as r,E as i,G as a,L as o,O as s,Ot as c,Q as l,R as u,T as d,Tt as f,Z as p,a as m,d as h,h as g,i as _,jt as v,k as y,nt as b,ot as x,st as S,vt as C,w}from"./iframe-ftQ3UJRP.js";import{i as T,n as E,r as D,t as O}from"./CspFieldMessages-fN9ffHuN.js";var k,A,j;function M(){return(M=e((()=>{h(),T(),E(),k=[`for`],A=[`id`,`placeholder`,`rows`,`disabled`,`aria-invalid`,`aria-describedby`],j=n({inheritAttrs:!1,__name:`CspTextarea`,props:o({placeholder:{},rows:{default:4},disabled:{type:Boolean,default:!1},error:{type:Boolean,default:!1},errorMessage:{},resize:{default:`vertical`},id:{default:()=>l()},label:{default:void 0}},{modelValue:{default:``},modelModifiers:{}}),emits:[`update:modelValue`],setup(e){let n=e,o=t(e,`modelValue`),l=p();return(t,p)=>(a(),i(`div`,{class:c([`csp-textarea-group`,{"csp-textarea-group--error":e.error}])},[e.label?(a(),i(`label`,{key:0,class:`csp-textarea-group__label`,for:e.id},v(e.label),9,k)):d(``,!0),S(r(`textarea`,u(f(l),{id:e.id,"onUpdate:modelValue":p[0]||=e=>o.value=e,class:[`csp-textarea`,[`csp-textarea--resize-${n.resize}`,{"csp-textarea--error":n.error}]],placeholder:n.placeholder,rows:n.rows,disabled:n.disabled,"aria-invalid":e.error||void 0,"aria-describedby":`${e.id}-messages`}),null,16,A),[[g,o.value]]),y(O,{id:`${e.id}-messages`},{default:x(()=>[e.error&&e.errorMessage?(a(),w(D,{key:0},{default:x(()=>[s(v(e.errorMessage),1)]),_:1})):d(``,!0)]),_:1},8,[`id`])],2))}})})))()}var N;function P(){return(P=e((()=>{M(),m(),N=_(j,[[`__scopeId`,`data-v-990fb45c`]]),j.__docgenInfo=Object.assign({displayName:j.name??j.__name},{exportName:`default`,displayName:`CspTextarea`,type:1,props:[{name:`placeholder`,global:!1,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`rows`,global:!1,default:`4`,description:``,tags:[],required:!1,type:`number | undefined`,schema:{kind:`enum`,type:`number | undefined`,schema:[`undefined`,`number`]},declarations:[]},{name:`disabled`,global:!1,default:`false`,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`error`,global:!1,default:`false`,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`errorMessage`,global:!1,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`resize`,global:!1,default:`"vertical"`,description:``,tags:[],required:!1,type:`"none" | "horizontal" | "vertical" | "both" | undefined`,schema:{kind:`enum`,type:`"none" | "horizontal" | "vertical" | "both" | undefined`,schema:[`undefined`,`"none"`,`"horizontal"`,`"vertical"`,`"both"`]},declarations:[]},{name:`id`,global:!1,default:`useId()`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`label`,global:!1,default:`undefined`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`modelValue`,global:!1,default:`""`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`key`,global:!0,description:``,tags:[],required:!1,type:`PropertyKey | undefined`,schema:{kind:`enum`,type:`PropertyKey | undefined`,schema:[`undefined`,`string`,`number`,`symbol`]},declarations:[]},{name:`ref`,global:!0,description:``,tags:[],required:!1,type:`VNodeRef | undefined`,schema:{kind:`enum`,type:`VNodeRef | undefined`,schema:[`undefined`,`string`,`Ref<any, any>`,{kind:`event`,type:`(ref: Element | ComponentPublicInstance<{}, {}, {}, {}, {}, {}, {}, {}, false, ComponentOptionsBase<any, any, any, any, any, any, any, any, any, {}, {}, string, {}, {}, {}, string, ComponentProvideOptions>, ... 4 more ..., any> | null, refs: Record<...>): void`}]},declarations:[]},{name:`ref_for`,global:!0,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`ref_key`,global:!0,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`onVue:beforeMount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:mounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:beforeUpdate`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:updated`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:beforeUnmount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:unmounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`class`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]},{name:`style`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]}],events:[{name:`update:modelValue`,description:``,tags:[],type:`[value: string]`,signature:`(event: "update:modelValue", value: string): void`,schema:[`string`],declarations:[]}],slots:[],exposed:[],sourceFiles:`/home/runner/work/csplab/csplab/src/web/frontend/src/components/base/CspTextarea/CspTextarea.vue`})})))()}var F,I,L,R,z,B,V,H;function U(){return(U=e((()=>{h(),P(),F={title:`Éléments/Génériques/CspTextarea`,component:N,tags:[`autodocs`],parameters:{controls:{include:[`modelValue`,`placeholder`,`rows`,`disabled`,`error`,`errorMessage`,`resize`,`label`]},docs:{description:{component:"Primitive de zone de texte générique, contrôlée via `v-model` (`modelValue` / `update:modelValue`)."}}},argTypes:{modelValue:{control:{type:`text`},description:`Valeur actuelle de la zone de texte (v-model).`,table:{type:{summary:`string`}}},placeholder:{control:{type:`text`},description:`Espace réservé natif affiché lorsque le champ est vide.`,table:{type:{summary:`string`}}},rows:{control:{type:`number`,min:1,max:20},description:`Nombre de lignes visibles.`,table:{type:{summary:`number`},defaultValue:{summary:`4`}}},disabled:{control:{type:`boolean`},description:`Désactive la saisie de l'utilisateur.`,table:{type:{summary:`boolean`},defaultValue:{summary:`false`}}},error:{control:{type:`boolean`},description:`Affiche le champ en état d'erreur.`,table:{type:{summary:`boolean`},defaultValue:{summary:`false`}}},errorMessage:{control:{type:`text`},description:"Message d'erreur optionnel, affiché lorsque `error` est actif.",table:{type:{summary:`string`}}},resize:{control:{type:`radio`},options:[`none`,`vertical`,`horizontal`,`both`],description:`Comportement de redimensionnement natif.`,table:{type:{summary:`none | vertical | horizontal | both`},defaultValue:{summary:`vertical`}}},class:{control:!1,table:{disable:!0}},style:{control:!1,table:{disable:!0}},key:{control:!1,table:{disable:!0}},ref:{control:!1,table:{disable:!0}},ref_for:{control:!1,table:{disable:!0}},ref_key:{control:!1,table:{disable:!0}}},args:{label:`Message`,modelValue:``,placeholder:`Tapez votre message…`,rows:4,disabled:!1,resize:`vertical`},render:e=>({components:{CspTextarea:N},setup(){let t=C(e.modelValue??``);b(()=>e.modelValue,e=>{t.value=e??``});function n(e){t.value=e}return{args:e,value:t,onUpdate:n}},template:`
      <StoryExamples narrow>
        <CspTextarea
          v-bind="args"
          :model-value="value"
          @update:model-value="onUpdate"
        />
      </StoryExamples>
    `})},I=[`none`,`vertical`,`horizontal`,`both`],L={},R={render:e=>({components:{CspTextarea:N},setup(){return{args:e}},template:`
      <StoryExamples narrow>
        <StoryExample label="Par défaut">
          <CspTextarea v-bind="args" placeholder="Tapez votre message…" />
        </StoryExample>
        <StoryExample label="Désactivé">
          <CspTextarea v-bind="args" :disabled="true" placeholder="Désactivé" />
        </StoryExample>
      </StoryExamples>
    `})},z={render:e=>({components:{CspTextarea:N},setup(){return{args:e,resizes:I}},template:`
      <StoryExamples narrow>
        <StoryExample
          v-for="r in resizes"
          :key="r"
          :label="'Redimensionnement : ' + r"
        >
          <CspTextarea
            v-bind="args"
            :resize="r"
            :rows="3"
            :modelValue="'Un texte sur\\nplusieurs lignes.'"
          />
        </StoryExample>
      </StoryExamples>
    `})},B={render:e=>({components:{CspTextarea:N},setup(){return{args:e,rowsVariants:[2,4,8]}},template:`
      <StoryExamples narrow>
        <StoryExample
          v-for="r in rowsVariants"
          :key="r"
          :label="'Lignes (rows) : ' + r"
        >
          <CspTextarea
            v-bind="args"
            :rows="r"
            :modelValue="'Contenu de démonstration'"
          />
        </StoryExample>
      </StoryExamples>
    `})},V={args:{label:`Message`,error:!0,errorMessage:`Ce champ est obligatoire.`,placeholder:`Tapez votre message…`,modelValue:``},render:e=>({components:{CspTextarea:N},setup(){let t=C(e.modelValue??``);return b(()=>e.modelValue,e=>{t.value=e??``}),{args:e,value:t}},template:`
      <StoryExamples narrow>
        <CspTextarea
          v-bind="args"
          :model-value="value"
          @update:model-value="value = $event"
        />
      </StoryExamples>
    `})},H=[`Default`,`States`,`Resizes`,`Rows`,`WithError`],L.parameters={...L.parameters,docs:{...L.parameters?.docs,source:{originalSource:`{}`,...L.parameters?.docs?.source}}},R.parameters={...R.parameters,docs:{...R.parameters?.docs,source:{originalSource:`{
  render: args => ({
    components: {
      CspTextarea
    },
    setup() {
      return {
        args
      };
    },
    template: \`
      <StoryExamples narrow>
        <StoryExample label="Par défaut">
          <CspTextarea v-bind="args" placeholder="Tapez votre message…" />
        </StoryExample>
        <StoryExample label="Désactivé">
          <CspTextarea v-bind="args" :disabled="true" placeholder="Désactivé" />
        </StoryExample>
      </StoryExamples>
    \`
  })
}`,...R.parameters?.docs?.source}}},z.parameters={...z.parameters,docs:{...z.parameters?.docs,source:{originalSource:`{
  render: args => ({
    components: {
      CspTextarea
    },
    setup() {
      return {
        args,
        resizes: RESIZES
      };
    },
    template: \`
      <StoryExamples narrow>
        <StoryExample
          v-for="r in resizes"
          :key="r"
          :label="'Redimensionnement : ' + r"
        >
          <CspTextarea
            v-bind="args"
            :resize="r"
            :rows="3"
            :modelValue="'Un texte sur\\\\nplusieurs lignes.'"
          />
        </StoryExample>
      </StoryExamples>
    \`
  })
}`,...z.parameters?.docs?.source}}},B.parameters={...B.parameters,docs:{...B.parameters?.docs,source:{originalSource:`{
  render: args => ({
    components: {
      CspTextarea
    },
    setup() {
      const rowsVariants = [2, 4, 8] as const;
      return {
        args,
        rowsVariants
      };
    },
    template: \`
      <StoryExamples narrow>
        <StoryExample
          v-for="r in rowsVariants"
          :key="r"
          :label="'Lignes (rows) : ' + r"
        >
          <CspTextarea
            v-bind="args"
            :rows="r"
            :modelValue="'Contenu de démonstration'"
          />
        </StoryExample>
      </StoryExamples>
    \`
  })
}`,...B.parameters?.docs?.source}}},V.parameters={...V.parameters,docs:{...V.parameters?.docs,source:{originalSource:`{
  args: {
    label: 'Message',
    error: true,
    errorMessage: 'Ce champ est obligatoire.',
    placeholder: 'Tapez votre message…',
    modelValue: ''
  },
  render: (args: CspTextareaProps) => ({
    components: {
      CspTextarea
    },
    setup() {
      const value = ref(args.modelValue ?? '');
      watch(() => args.modelValue, nextValue => {
        value.value = nextValue ?? '';
      });
      return {
        args,
        value
      };
    },
    template: \`
      <StoryExamples narrow>
        <CspTextarea
          v-bind="args"
          :model-value="value"
          @update:model-value="value = $event"
        />
      </StoryExamples>
    \`
  })
}`,...V.parameters?.docs?.source}}}})))()}U();export{L as Default,z as Resizes,B as Rows,R as States,V as WithError,H as __namedExportsOrder,F as default};