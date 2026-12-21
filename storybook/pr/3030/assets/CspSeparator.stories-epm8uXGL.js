import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{A as t,G as n,J as r,M as i,Ot as a,R as o,S as s,Tt as c,a as l,d as u,i as d,kt as f,ot as p,w as m}from"./iframe-CpefTK_3.js";import{n as h,t as g}from"./Primitive-BoAmdtGi.js";var _;function v(){return(v=e((()=>{h(),u(),_=t({__name:`BaseSeparator`,props:{orientation:{type:String,required:!1,default:`horizontal`},decorative:{type:Boolean,required:!1},asChild:{type:Boolean,required:!1},as:{type:null,required:!1}},setup(e){let t=e,i=[`horizontal`,`vertical`];function a(e){return i.includes(e)}let l=s(()=>a(t.orientation)?t.orientation:`horizontal`),u=s(()=>l.value===`vertical`?t.orientation:void 0),d=s(()=>t.decorative?{role:`none`}:{"aria-orientation":u.value,role:`separator`});return(e,t)=>(n(),m(c(g),o({as:e.as,"as-child":e.asChild,"data-orientation":l.value},d.value),{default:p(()=>[r(e.$slots,`default`)]),_:3},16,[`as`,`as-child`,`data-orientation`]))}})})))()}var y;function b(){return(b=e((()=>{v(),u(),y=t({__name:`Separator`,props:{orientation:{type:String,required:!1,default:`horizontal`},decorative:{type:Boolean,required:!1},asChild:{type:Boolean,required:!1},as:{type:null,required:!1}},setup(e){let t=e;return(e,a)=>(n(),m(_,f(i(t)),{default:p(()=>[r(e.$slots,`default`)]),_:3},16))}})})))()}var x;function S(){return(S=e((()=>{u(),b(),x=t({__name:`CspSeparator`,props:{orientation:{default:`horizontal`},decorative:{type:Boolean,default:!1},size:{default:`md`},variant:{default:`default`}},setup(e){return(t,r)=>(n(),m(c(y),{class:a([`csp-separator`,[`csp-separator--${e.orientation}`,`csp-separator--${e.size}`,`csp-separator--${e.variant}`]]),orientation:e.orientation,decorative:e.decorative},null,8,[`class`,`orientation`,`decorative`]))}})})))()}var C;function w(){return(w=e((()=>{S(),l(),C=d(x,[[`__scopeId`,`data-v-42ff2966`]]),x.__docgenInfo=Object.assign({displayName:x.name??x.__name},{exportName:`default`,displayName:`CspSeparator`,type:1,props:[{name:`orientation`,global:!1,default:`"horizontal"`,description:``,tags:[],required:!1,type:`"horizontal" | "vertical" | undefined`,schema:{kind:`enum`,type:`"horizontal" | "vertical" | undefined`,schema:[`undefined`,`"horizontal"`,`"vertical"`]},declarations:[]},{name:`decorative`,global:!1,default:`false`,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`size`,global:!1,default:`"md"`,description:``,tags:[],required:!1,type:`"md" | "sm" | "lg" | undefined`,schema:{kind:`enum`,type:`"md" | "sm" | "lg" | undefined`,schema:[`undefined`,`"md"`,`"sm"`,`"lg"`]},declarations:[]},{name:`variant`,global:!1,default:`"default"`,description:``,tags:[],required:!1,type:`"default" | "subtle" | "strong" | undefined`,schema:{kind:`enum`,type:`"default" | "subtle" | "strong" | undefined`,schema:[`undefined`,`"default"`,`"subtle"`,`"strong"`]},declarations:[]},{name:`key`,global:!0,description:``,tags:[],required:!1,type:`PropertyKey | undefined`,schema:{kind:`enum`,type:`PropertyKey | undefined`,schema:[`undefined`,`string`,`number`,`symbol`]},declarations:[]},{name:`ref`,global:!0,description:``,tags:[],required:!1,type:`VNodeRef | undefined`,schema:{kind:`enum`,type:`VNodeRef | undefined`,schema:[`undefined`,`string`,`Ref<any, any>`,{kind:`event`,type:`(ref: Element | ComponentPublicInstance<{}, {}, {}, {}, {}, {}, {}, {}, false, ComponentOptionsBase<any, any, any, any, any, any, any, any, any, {}, {}, string, {}, {}, {}, string, ComponentProvideOptions>, ... 4 more ..., any> | null, refs: Record<...>): void`}]},declarations:[]},{name:`ref_for`,global:!0,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`ref_key`,global:!0,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`onVue:beforeMount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:mounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:beforeUpdate`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:updated`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:beforeUnmount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:unmounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`class`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]},{name:`style`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]}],events:[],slots:[],exposed:[],sourceFiles:`/home/runner/work/csplab/csplab/src/web/frontend/src/components/base/CspSeparator/CspSeparator.vue`})})))()}var T,E,D,O,k,A,j,M,N,P;function F(){return(F=e((()=>{w(),T={title:`Éléments/Génériques/CspSeparator`,component:C,tags:[`autodocs`],parameters:{controls:{include:[`orientation`,`size`,`variant`,`decorative`]},docs:{description:{component:`Séparateur visuel ou sémantique pour diviser le contenu. Basé sur Reka UI Separator.`}}},argTypes:{orientation:{control:{type:`radio`},options:[`horizontal`,`vertical`],description:`Orientation du séparateur.`,table:{type:{summary:`horizontal | vertical`},defaultValue:{summary:`horizontal`}}},size:{control:{type:`radio`},options:[`sm`,`md`,`lg`],description:`Taille (épaisseur) du séparateur.`,table:{type:{summary:`sm | md | lg`},defaultValue:{summary:`md`}}},variant:{control:{type:`radio`},options:[`default`,`subtle`,`strong`],description:`Variante visuelle du séparateur.`,table:{type:{summary:`default | subtle | strong`},defaultValue:{summary:`default`}}},decorative:{control:{type:`boolean`},description:`Si activé, le séparateur est purement décoratif et retiré de l'arbre d'accessibilité.`,table:{type:{summary:`boolean`},defaultValue:{summary:`false`}}},class:{control:!1,table:{disable:!0}},style:{control:!1,table:{disable:!0}},key:{control:!1,table:{disable:!0}},ref:{control:!1,table:{disable:!0}},ref_for:{control:!1,table:{disable:!0}},ref_key:{control:!1,table:{disable:!0}}},args:{orientation:`horizontal`,size:`md`,variant:`default`,decorative:!1},render:e=>({components:{CspSeparator:C},setup(){return{args:e}},template:`<CspSeparator v-bind="args" />`})},E=[`default`,`subtle`,`strong`],D=[`sm`,`md`,`lg`],O={args:{orientation:`horizontal`}},k={render:e=>({components:{CspSeparator:C},setup(){return{variants:E,args:e}},template:`
      <StoryExamples narrow>
        <StoryExample v-for="v in variants" :key="v" :label="v">
          <CspSeparator v-bind="args" :variant="v" orientation="horizontal" />
        </StoryExample>
      </StoryExamples>
    `})},A={render:e=>({components:{CspSeparator:C},setup(){return{variants:E,args:e}},template:`
      <StoryExamples direction="row">
        <StoryExample v-for="v in variants" :key="v" :label="v">
          <CspSeparator v-bind="args" :variant="v" orientation="vertical" style="height: 4rem;" />
        </StoryExample>
      </StoryExamples>
    `})},j={render:e=>({components:{CspSeparator:C},setup(){return{sizes:D,args:e}},template:`
      <StoryExamples narrow>
        <StoryExample v-for="s in sizes" :key="s" :label="s">
          <CspSeparator v-bind="args" :size="s" orientation="horizontal" />
        </StoryExample>
      </StoryExamples>
    `})},M={render:()=>({components:{CspSeparator:C},template:`
      <div style="width: 100%; max-width: 28rem;">
        <div style="padding: var(--csp-space-4);">
          <h3 style="margin-bottom: var(--csp-space-2);">Section 1</h3>
          <p style="font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">Contenu de la première section.</p>
        </div>
        <CspSeparator />
        <div style="padding: var(--csp-space-4);">
          <h3 style="margin-bottom: var(--csp-space-2);">Section 2</h3>
          <p style="font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">Contenu de la deuxième section.</p>
        </div>
        <CspSeparator variant="subtle" />
        <div style="padding: var(--csp-space-4);">
          <h3 style="margin-bottom: var(--csp-space-2);">Section 3</h3>
          <p style="font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">Contenu de la troisième section.</p>
        </div>
      </div>
    `})},N={render:()=>({components:{CspSeparator:C},template:`
      <div style="display: flex; align-items: center; gap: var(--csp-space-4); height: 2rem;">
        <span style="font-size: var(--csp-font-size-sm);">Élément 1</span>
        <CspSeparator orientation="vertical" style="height: 100%;" />
        <span style="font-size: var(--csp-font-size-sm);">Élément 2</span>
        <CspSeparator orientation="vertical" variant="subtle" style="height: 100%;" />
        <span style="font-size: var(--csp-font-size-sm);">Élément 3</span>
      </div>
    `})},P=[`Default`,`Horizontal`,`Vertical`,`Sizes`,`InContext`,`VerticalInContext`],O.parameters={...O.parameters,docs:{...O.parameters?.docs,source:{originalSource:`{
  args: {
    orientation: 'horizontal'
  }
}`,...O.parameters?.docs?.source}}},k.parameters={...k.parameters,docs:{...k.parameters?.docs,source:{originalSource:`{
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
}`,...k.parameters?.docs?.source}}},A.parameters={...A.parameters,docs:{...A.parameters?.docs,source:{originalSource:`{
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
      <StoryExamples direction="row">
        <StoryExample v-for="v in variants" :key="v" :label="v">
          <CspSeparator v-bind="args" :variant="v" orientation="vertical" style="height: 4rem;" />
        </StoryExample>
      </StoryExamples>
    \`
  })
}`,...A.parameters?.docs?.source}}},j.parameters={...j.parameters,docs:{...j.parameters?.docs,source:{originalSource:`{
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
}`,...j.parameters?.docs?.source}}},M.parameters={...M.parameters,docs:{...M.parameters?.docs,source:{originalSource:`{
  render: () => ({
    components: {
      CspSeparator
    },
    template: \`
      <div style="width: 100%; max-width: 28rem;">
        <div style="padding: var(--csp-space-4);">
          <h3 style="margin-bottom: var(--csp-space-2);">Section 1</h3>
          <p style="font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">Contenu de la première section.</p>
        </div>
        <CspSeparator />
        <div style="padding: var(--csp-space-4);">
          <h3 style="margin-bottom: var(--csp-space-2);">Section 2</h3>
          <p style="font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">Contenu de la deuxième section.</p>
        </div>
        <CspSeparator variant="subtle" />
        <div style="padding: var(--csp-space-4);">
          <h3 style="margin-bottom: var(--csp-space-2);">Section 3</h3>
          <p style="font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">Contenu de la troisième section.</p>
        </div>
      </div>
    \`
  })
}`,...M.parameters?.docs?.source}}},N.parameters={...N.parameters,docs:{...N.parameters?.docs,source:{originalSource:`{
  render: () => ({
    components: {
      CspSeparator
    },
    template: \`
      <div style="display: flex; align-items: center; gap: var(--csp-space-4); height: 2rem;">
        <span style="font-size: var(--csp-font-size-sm);">Élément 1</span>
        <CspSeparator orientation="vertical" style="height: 100%;" />
        <span style="font-size: var(--csp-font-size-sm);">Élément 2</span>
        <CspSeparator orientation="vertical" variant="subtle" style="height: 100%;" />
        <span style="font-size: var(--csp-font-size-sm);">Élément 3</span>
      </div>
    \`
  })
}`,...N.parameters?.docs?.source}}}})))()}F();export{O as Default,k as Horizontal,M as InContext,j as Sizes,A as Vertical,N as VerticalInContext,P as __namedExportsOrder,T as default};