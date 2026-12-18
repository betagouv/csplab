import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{C as t,Ct as n,D as r,E as i,Et as a,F as o,I as s,O as c,Ot as l,S as u,U as d,X as f,Y as p,Z as m,at as h,b as g,d as _,et as v,gt as y,it as b,kt as x,l as S,w as C,x as w}from"./iframe-CCunzniV.js";import{n as T,t as E}from"./_plugin-vue_export-helper-BeaddzQ0.js";import{i as D,n as O,r as k,t as A}from"./CspFieldMessages-CEFKvP4i.js";var j,M,N,P;function F(){return(F=e((()=>{S(),D(),O(),j=[`for`],M={key:0,class:`csp-input-group__hint`},N=[`id`,`name`,`type`,`placeholder`,`disabled`,`aria-invalid`,`aria-describedby`],P=c({inheritAttrs:!1,__name:`CspInput`,props:o({type:{default:`text`},placeholder:{},size:{default:`md`},disabled:{type:Boolean,default:!1},error:{type:Boolean,default:!1},errorMessage:{},id:{default:()=>f()},name:{},label:{},hint:{}},{modelValue:{default:``},modelModifiers:{}}),emits:[`update:modelValue`],setup(e){let o=m(e,`modelValue`),c=p(),f=g(()=>{let{class:e,style:t,...n}=c;return n});return(p,m)=>(d(),C(`div`,{class:a([`csp-input-group`,[n(c).class,{"csp-input-group--error":e.error}]]),style:l(n(c).style)},[e.label?(d(),C(`label`,{key:0,class:`csp-input-group__label`,for:e.id},[i(x(e.label)+` `,1),e.hint?(d(),C(`span`,M,x(e.hint),1)):t(``,!0)],8,j)):t(``,!0),h(w(`input`,s(f.value,{id:e.id,"onUpdate:modelValue":m[0]||=e=>o.value=e,name:e.name,type:e.type,placeholder:e.placeholder,disabled:e.disabled,"aria-invalid":e.error||void 0,"aria-describedby":`${e.id}-messages`,class:[`csp-input`,[`csp-input--${e.size}`,{"csp-input--error":e.error}]]}),null,16,N),[[_,o.value]]),r(A,{id:`${e.id}-messages`},{default:b(()=>[e.error&&e.errorMessage?(d(),u(k,{key:0},{default:b(()=>[i(x(e.errorMessage),1)]),_:1})):t(``,!0)]),_:1},8,[`id`])],6))}})})))()}var I;function L(){return(L=e((()=>{F(),T(),I=E(P,[[`__scopeId`,`data-v-e51a70c9`]]),P.__docgenInfo=Object.assign({displayName:P.name??P.__name},{exportName:`default`,displayName:`CspInput`,type:1,props:[{name:`type`,global:!1,default:`"text"`,description:``,tags:[],required:!1,type:`"number" | "text" | "search" | "email" | "password" | "tel" | "url" | undefined`,schema:{kind:`enum`,type:`"number" | "text" | "search" | "email" | "password" | "tel" | "url" | undefined`,schema:[`undefined`,`"number"`,`"text"`,`"search"`,`"email"`,`"password"`,`"tel"`,`"url"`]},declarations:[]},{name:`placeholder`,global:!1,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`size`,global:!1,default:`"md"`,description:``,tags:[],required:!1,type:`"sm" | "md" | "lg" | undefined`,schema:{kind:`enum`,type:`"sm" | "md" | "lg" | undefined`,schema:[`undefined`,`"sm"`,`"md"`,`"lg"`]},declarations:[]},{name:`disabled`,global:!1,default:`false`,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`error`,global:!1,default:`false`,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`errorMessage`,global:!1,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`id`,global:!1,default:`useId()`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`name`,global:!1,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`label`,global:!1,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`hint`,global:!1,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`modelValue`,global:!1,default:`""`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`key`,global:!0,description:``,tags:[],required:!1,type:`PropertyKey | undefined`,schema:{kind:`enum`,type:`PropertyKey | undefined`,schema:[`undefined`,`string`,`number`,`symbol`]},declarations:[]},{name:`ref`,global:!0,description:``,tags:[],required:!1,type:`VNodeRef | undefined`,schema:{kind:`enum`,type:`VNodeRef | undefined`,schema:[`undefined`,`string`,`Ref<any, any>`,{kind:`event`,type:`(ref: Element | ComponentPublicInstance<{}, {}, {}, {}, {}, {}, {}, {}, false, ComponentOptionsBase<any, any, any, any, any, any, any, any, any, {}, {}, string, {}, {}, {}, string, ComponentProvideOptions>, ... 4 more ..., any> | null, refs: Record<...>): void`}]},declarations:[]},{name:`ref_for`,global:!0,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`ref_key`,global:!0,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`onVue:beforeMount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:mounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:beforeUpdate`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:updated`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:beforeUnmount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:unmounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`class`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]},{name:`style`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]}],events:[{name:`update:modelValue`,description:``,tags:[],type:`[value: string]`,signature:`(event: "update:modelValue", value: string): void`,schema:[`string`],declarations:[]}],slots:[],exposed:[],sourceFiles:`/home/runner/work/csplab/csplab/src/web/frontend/src/components/base/CspInput/CspInput.vue`})})))()}var R,z,B,V,H,U,W,G,K;function q(){return(q=e((()=>{S(),L(),R={title:`Éléments/Génériques/CspInput`,component:I,tags:[`autodocs`],parameters:{controls:{include:[`modelValue`,`type`,`placeholder`,`size`,`disabled`,`error`,`errorMessage`,`id`,`name`,`label`,`hint`]},docs:{description:{component:`Champ de saisie de texte.`}}},argTypes:{modelValue:{control:{type:`text`},description:`Valeur actuelle (v-model).`,table:{type:{summary:`string`}}},type:{control:{type:`radio`},options:[`text`,`email`,`password`,`search`,`tel`,`url`,`number`],description:`Type d'entrée natif.`,table:{type:{summary:`text | email | password | search | tel | url | number`},defaultValue:{summary:`text`}}},placeholder:{control:{type:`text`},description:`Texte d'espace réservé (placeholder).`,table:{type:{summary:`string`}}},size:{control:{type:`radio`},options:[`sm`,`md`,`lg`],description:`Taille de l'entrée.`,table:{type:{summary:`sm | md | lg`},defaultValue:{summary:`md`}}},disabled:{control:{type:`boolean`},description:`Désactive l'entrée.`,table:{type:{summary:`boolean`},defaultValue:{summary:`false`}}},error:{control:{type:`boolean`},description:`Affiche le champ en état d'erreur.`,table:{type:{summary:`boolean`},defaultValue:{summary:`false`}}},errorMessage:{control:{type:`text`},description:"Message d'erreur optionnel, affiché lorsque `error` est actif.",table:{type:{summary:`string`}}},id:{control:{type:`text`},description:`ID optionnel pour l'association du label.`,table:{type:{summary:`string`}}},name:{control:{type:`text`},description:`Nom optionnel pour la soumission du formulaire.`,table:{type:{summary:`string`}}},hint:{control:{type:`text`},description:`Aide affichée sous le libellé, dont elle fait partie et qui la porte dans le nom accessible.`,table:{type:{summary:`string`}}},class:{control:!1,table:{disable:!0}},style:{control:!1,table:{disable:!0}},key:{control:!1,table:{disable:!0}},ref:{control:!1,table:{disable:!0}},ref_for:{control:!1,table:{disable:!0}},ref_key:{control:!1,table:{disable:!0}}},args:{modelValue:``,type:`text`,placeholder:`Saisir un texte`,size:`md`,disabled:!1,id:`base-input-story`,name:`base-input`,label:`Libellé`},render:e=>({components:{CspInput:I},setup(){let t=y(e.modelValue??``);v(()=>e.modelValue,e=>{t.value=e??``});function n(e){t.value=e}return{args:e,value:t,handleUpdate:n}},template:`
      <div style="width: 24rem;">
        <CspInput
          v-bind="args"
          :model-value="value"
          @update:model-value="handleUpdate"
        />
      </div>
    `})},z=[`sm`,`md`,`lg`],B=[`text`,`email`,`password`,`search`,`tel`,`url`,`number`],V={},H={args:{disabled:!0,modelValue:`Valeur non modifiable`}},U={render:e=>({components:{CspInput:I},setup(){return{sizes:z,args:e}},template:`
      <div style="display: flex; flex-direction: column; gap: var(--csp-space-6);">
        <div
          v-for="s in sizes"
          :key="s"
          style="width: 24rem;"
        >
          <p style="margin-bottom: var(--csp-space-2);">{{ s }}</p>
          <CspInput
            v-bind="args"
            :size="s"
            :model-value="'Texte'"
          />
        </div>
      </div>
    `})},W={render:e=>({components:{CspInput:I},setup(){return{types:B,args:e}},template:`
      <div style="display: flex; flex-direction: column; gap: var(--csp-space-6);">
        <div
          v-for="t in types"
          :key="t"
          style="width: 24rem;"
        >
          <p style="margin-bottom: var(--csp-space-2);">{{ t }}</p>
          <CspInput
            v-bind="args"
            :type="t"
            :model-value="t === 'password' ? 'secret' : 'Texte'"
          />
        </div>
      </div>
    `})},G={args:{label:`Libellé input`,error:!0,errorMessage:`Ce champ est obligatoire.`,modelValue:``},render:e=>({components:{CspInput:I},setup(){let t=y(e.modelValue??``);return v(()=>e.modelValue,e=>{t.value=e??``}),{args:e,value:t}},template:`
      <div style="width: 24rem;">
        <CspInput
          v-bind="args"
          :model-value="value"
          @update:model-value="value = $event"
        />
      </div>
    `})},K=[`Default`,`Disabled`,`Sizes`,`Types`,`WithError`],V.parameters={...V.parameters,docs:{...V.parameters?.docs,source:{originalSource:`{}`,...V.parameters?.docs?.source}}},H.parameters={...H.parameters,docs:{...H.parameters?.docs,source:{originalSource:`{
  args: {
    disabled: true,
    modelValue: 'Valeur non modifiable'
  }
}`,...H.parameters?.docs?.source}}},U.parameters={...U.parameters,docs:{...U.parameters?.docs,source:{originalSource:`{
  render: args => ({
    components: {
      CspInput
    },
    setup() {
      return {
        sizes: SIZES,
        args
      };
    },
    template: \`
      <div style="display: flex; flex-direction: column; gap: var(--csp-space-6);">
        <div
          v-for="s in sizes"
          :key="s"
          style="width: 24rem;"
        >
          <p style="margin-bottom: var(--csp-space-2);">{{ s }}</p>
          <CspInput
            v-bind="args"
            :size="s"
            :model-value="'Texte'"
          />
        </div>
      </div>
    \`
  })
}`,...U.parameters?.docs?.source}}},W.parameters={...W.parameters,docs:{...W.parameters?.docs,source:{originalSource:`{
  render: args => ({
    components: {
      CspInput
    },
    setup() {
      return {
        types: TYPES,
        args
      };
    },
    template: \`
      <div style="display: flex; flex-direction: column; gap: var(--csp-space-6);">
        <div
          v-for="t in types"
          :key="t"
          style="width: 24rem;"
        >
          <p style="margin-bottom: var(--csp-space-2);">{{ t }}</p>
          <CspInput
            v-bind="args"
            :type="t"
            :model-value="t === 'password' ? 'secret' : 'Texte'"
          />
        </div>
      </div>
    \`
  })
}`,...W.parameters?.docs?.source}}},G.parameters={...G.parameters,docs:{...G.parameters?.docs,source:{originalSource:`{
  args: {
    label: 'Libellé input',
    error: true,
    errorMessage: 'Ce champ est obligatoire.',
    modelValue: ''
  },
  render: (args: CspInputProps) => ({
    components: {
      CspInput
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
      <div style="width: 24rem;">
        <CspInput
          v-bind="args"
          :model-value="value"
          @update:model-value="value = $event"
        />
      </div>
    \`
  })
}`,...G.parameters?.docs?.source}}}})))()}q();export{V as Default,H as Disabled,U as Sizes,W as Types,G as WithError,K as __namedExportsOrder,R as default};