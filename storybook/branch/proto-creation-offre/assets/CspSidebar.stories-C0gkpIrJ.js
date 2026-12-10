import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{A as t,E as n,Ht as r,I as ee,Jt as i,K as a,L as o,M as s,N as c,Nt as te,P as l,R as u,bt as d,c as ne,ft as re,gt as f,ht as ie,j as p,m,o as h,ot as ae,pt as oe,q as g,rt as _,st as v}from"./iframe-CpIaqBhR.js";import{n as y,t as se}from"./CspIcon-BJLTadOz.js";import{n as b,t as x}from"./_plugin-vue_export-helper-BeaddzQ0.js";import{n as ce,t as le}from"./CspAvatar-C3ErFHKC.js";import{a as S,c as ue,i as de,l as fe,n as pe,o as me,r as he,s as ge,t as _e}from"./ListboxItem-2QDu_IdN.js";import{E as ve,T as ye,n as be,t as xe}from"./useForwardExpose-Dbnfoyxa.js";import{n as C,t as w}from"./Primitive-DI2RSAQm.js";import{n as Se,t as Ce}from"./useId-Bi-t7m9E.js";import{n as we,t as Te}from"./CspPopover-WfudNGcV.js";import{n as Ee,t as De}from"./CspButton-Ch3gBQzB.js";import{n as Oe,t as ke}from"./CspPageHeader-BMJFqoIV.js";import{a as T,c as Ae,d as je,f as Me,g as Ne,h as Pe,i as Fe,l as Ie,m as Le,n as Re,o as ze,p as Be,r as E,s as Ve,t as He,u as Ue}from"./CspSidebarUser-BXwr3WlY.js";var D,O,k;function A(){return(A=e((()=>{ve(),Ce(),C(),m(),[D,O]=ye(`ListboxGroup`),k=u({__name:`ListboxGroup`,props:{asChild:{type:Boolean,required:!1},as:{type:null,required:!1}},setup(e){let t=e,n=Se(void 0,`reka-listbox-group`);return O({id:n}),(e,ee)=>(_(),s(r(w),g({role:`group`},t,{"aria-labelledby":r(n)}),{default:d(()=>[v(e.$slots,`default`)]),_:3},16,[`aria-labelledby`]))}})})))()}var j;function M(){return(M=e((()=>{C(),A(),m(),j=u({__name:`ListboxGroupLabel`,props:{for:{type:String,required:!1},asChild:{type:Boolean,required:!1},as:{type:null,required:!1,default:`div`}},setup(e){let t=e,n=D({id:``});return(e,ee)=>(_(),s(r(w),g(t,{id:r(n).id}),{default:d(()=>[v(e.$slots,`default`)]),_:3},16,[`id`]))}})})))()}var N;function P(){return(P=e((()=>{xe(),C(),pe(),m(),N=u({__name:`ListboxItemIndicator`,props:{asChild:{type:Boolean,required:!1},as:{type:null,required:!1,default:`span`}},setup(e){let t=e;be();let n=he();return(e,ee)=>r(n).isSelected.value?(_(),s(r(w),g({key:0,"aria-hidden":`true`},t),{default:d(()=>[v(e.$slots,`default`)]),_:3},16)):c(`v-if`,!0)}})})))()}var F,I,L,We,Ge,Ke,qe,R;function Je(){return(Je=e((()=>{m(),ge(),S(),A(),M(),pe(),P(),fe(),y(),we(),Fe(),F={class:`csp-sidebar-switcher__filter`},I=[`for`],L={class:`csp-sidebar-switcher__filter-field`},We={key:0,class:`csp-sidebar-switcher__separator`,"aria-hidden":`true`},Ge={class:`csp-sidebar-switcher__option-text`},Ke={key:0,class:`csp-sidebar-switcher__option-description`},qe={class:`csp-sidebar-switcher__empty`,role:`status`},R=u({inheritAttrs:!1,__name:`CspSidebarSwitcher`,props:a({title:{},groups:{},selected:{default:null},filterLabel:{default:void 0},filterPlaceholder:{default:void 0},emptyLabel:{default:`Aucun résultat`}},{search:{default:``},searchModifiers:{}}),emits:a([`select`],[`update:search`]),setup(e,{emit:a}){let u=e,ne=a,m=oe(e,`search`),h=te(!1),y=re(),b=t(()=>u.groups.filter(e=>e.options.length>0)),x=t(()=>b.value.reduce((e,t)=>e+t.options.length,0)),ce=t(()=>!u.filterLabel&&x.value<=1),le=t(()=>h.value&&x.value===0?u.emptyLabel:``);f(h,e=>{e||(m.value=``)});let S=ie(`listbox`);f(()=>u.groups,()=>{m.value&&S.value?.highlightFirstItem()});function fe(e){h.value=!1,ne(`select`,e)}return(t,a)=>ce.value?(_(),s(E,{key:0,static:``,title:e.title},{leading:d(()=>[v(t.$slots,`leading`,{},void 0,!0)]),_:3},8,[`title`])):(_(),s(Te,{key:1,open:h.value,"onUpdate:open":a[1]||=e=>h.value=e,side:`bottom`,align:`start`,padding:`menu`,"collision-padding":0},{trigger:d(()=>[o(E,g({title:e.title},t.$attrs),{leading:d(()=>[v(t.$slots,`leading`,{},void 0,!0)]),_:3},16,[`title`])]),default:d(()=>[o(r(ue),{ref_key:`listbox`,ref:S,class:`csp-sidebar-switcher`,"model-value":e.selected??void 0,"highlight-on-hover":``},{default:d(()=>[e.filterLabel?(_(),l(n,{key:0},[p(`div`,F,[p(`label`,{for:r(y),class:`csp-sidebar-switcher__label`},i(e.filterLabel),9,I),p(`span`,L,[o(se,{name:`ri:search-line`,class:`csp-sidebar-switcher__filter-icon`,"aria-hidden":`true`}),o(r(de),{id:r(y),modelValue:m.value,"onUpdate:modelValue":a[0]||=e=>m.value=e,type:`search`,autocomplete:`off`,class:`csp-sidebar-switcher__filter-input`,placeholder:e.filterPlaceholder,"auto-focus":``},null,8,[`id`,`modelValue`,`placeholder`])])]),a[2]||=p(`div`,{class:`csp-sidebar-switcher__separator`,"aria-hidden":`true`},null,-1)],64)):c(``,!0),o(r(me),{class:`csp-sidebar-switcher__content`},{default:d(()=>[(_(!0),l(n,null,ae(b.value,(e,t)=>(_(),l(n,{key:e.label??t},[t>0?(_(),l(`div`,We)):c(``,!0),o(r(k),null,{default:d(()=>[e.label?(_(),s(r(j),{key:0,class:`csp-sidebar-switcher__label csp-sidebar-switcher__group-label`},{default:d(()=>[ee(i(e.label),1)]),_:2},1024)):c(``,!0),(_(!0),l(n,null,ae(e.options,e=>(_(),s(r(_e),{key:e.value,value:e.value,class:`csp-sidebar-switcher__option`,onSelect:t=>fe(e.value)},{default:d(()=>[p(`span`,Ge,[p(`span`,null,i(e.label),1),e.description?(_(),l(`span`,Ke,i(e.description),1)):c(``,!0)]),o(r(N),{class:`csp-sidebar-switcher__option-indicator`},{default:d(()=>[o(se,{name:`ri:check-line`})]),_:1})]),_:2},1032,[`value`,`onSelect`]))),128))]),_:2},1024)],64))),128))]),_:1}),p(`p`,qe,i(le.value),1)]),_:1},8,[`model-value`])]),_:3},8,[`open`]))}})})))()}var Ye;function Xe(){return(Xe=e((()=>{Je(),b(),Ye=x(R,[[`__scopeId`,`data-v-6b439f60`]]),R.__docgenInfo=Object.assign({displayName:R.name??R.__name},{exportName:`default`,displayName:`CspSidebarSwitcher`,type:1,props:[{name:`title`,global:!1,description:``,tags:[],required:!0,type:`string`,schema:`string`,declarations:[]},{name:`groups`,global:!1,description:``,tags:[],required:!0,type:`CspSidebarSwitcherGroup[]`,schema:{kind:`array`,type:`CspSidebarSwitcherGroup[]`},declarations:[]},{name:`selected`,global:!1,default:`null`,description:``,tags:[],required:!1,type:`string | null | undefined`,schema:{kind:`enum`,type:`string | null | undefined`,schema:[`undefined`,`null`,`string`]},declarations:[]},{name:`filterLabel`,global:!1,default:`undefined`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`filterPlaceholder`,global:!1,default:`undefined`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`emptyLabel`,global:!1,default:`"Aucun résultat"`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`search`,global:!1,default:`""`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`key`,global:!0,description:``,tags:[],required:!1,type:`PropertyKey | undefined`,schema:{kind:`enum`,type:`PropertyKey | undefined`,schema:[`undefined`,`string`,`number`,`symbol`]},declarations:[]},{name:`ref`,global:!0,description:``,tags:[],required:!1,type:`VNodeRef | undefined`,schema:{kind:`enum`,type:`VNodeRef | undefined`,schema:[`undefined`,`string`,`Ref<any, any>`,{kind:`event`,type:`(ref: Element | ComponentPublicInstance<{}, {}, {}, {}, {}, {}, {}, {}, false, ComponentOptionsBase<any, any, any, any, any, any, any, any, any, {}, {}, string, {}, {}, {}, string, ComponentProvideOptions>, ... 4 more ..., any> | null, refs: Record<...>): void`}]},declarations:[]},{name:`ref_for`,global:!0,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`ref_key`,global:!0,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`onVue:beforeMount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:mounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:beforeUpdate`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:updated`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:beforeUnmount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:unmounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`class`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]},{name:`style`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]}],events:[{name:`update:search`,description:``,tags:[],type:`[value: string]`,signature:`(event: "update:search", value: string): void`,schema:[`string`],declarations:[]},{name:`select`,description:``,tags:[],type:`[value: string]`,signature:`(event: "select", value: string): void`,schema:[`string`],declarations:[]}],slots:[{name:`leading`,type:`{}`,description:``,tags:[],schema:{kind:`object`,type:`{}`},declarations:[]}],exposed:[],sourceFiles:`/home/runner/work/csplab/csplab/src/web/frontend/src/components/layout/CspSidebar/CspSidebarSwitcher.vue`})})))()}var z;function Ze(){return(Ze=e((()=>{m(),Ee(),Pe(),z=u({__name:`CspSidebarTrigger`,setup(e){let{toggle:t,isMobile:n}=Ne();return(e,ee)=>r(n)?(_(),s(De,{key:0,variant:`tertiary-no-outline`,size:`sm`,icon:`ri:menu-line`,"aria-label":`Ouvrir le menu`,onClick:r(t)},null,8,[`onClick`])):c(``,!0)}})})))()}var Qe;function $e(){return($e=e((()=>{Ze(),Qe=z,z.__docgenInfo=Object.assign({displayName:z.name??z.__name},{exportName:`default`,displayName:`CspSidebarTrigger`,type:1,props:[{name:`key`,global:!0,description:``,tags:[],required:!1,type:`PropertyKey | undefined`,schema:{kind:`enum`,type:`PropertyKey | undefined`,schema:[`undefined`,`string`,`number`,`symbol`]},declarations:[]},{name:`ref`,global:!0,description:``,tags:[],required:!1,type:`VNodeRef | undefined`,schema:{kind:`enum`,type:`VNodeRef | undefined`,schema:[`undefined`,`string`,`Ref<any, any>`,{kind:`event`,type:`(ref: Element | ComponentPublicInstance<{}, {}, {}, {}, {}, {}, {}, {}, false, ComponentOptionsBase<any, any, any, any, any, any, any, any, any, {}, {}, string, {}, {}, {}, string, ComponentProvideOptions>, ... 4 more ..., any> | null, refs: Record<...>): void`}]},declarations:[]},{name:`ref_for`,global:!0,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`ref_key`,global:!0,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`onVue:beforeMount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:mounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:beforeUpdate`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:updated`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:beforeUnmount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:unmounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`class`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]},{name:`style`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]}],events:[],slots:[],exposed:[],sourceFiles:`/home/runner/work/csplab/csplab/src/web/frontend/src/components/layout/CspSidebar/CspSidebarTrigger.vue`})})))()}function B(e,n){return{args:{defaultExpanded:!0,persistState:!1},parameters:{docs:{description:{story:n}}},render:n=>({components:{...U,CspAvatar:le,CspSidebarSwitcher:Ye,CspPageHeader:ke},setup(){let r=te(``),ee=t(()=>e.groupsFor(r.value)),i=[{label:`Accueil`,to:`/`},{label:`Page`}],a=`${e.title}. Changer d'espace`;return{defaultExpanded:n.defaultExpanded,persistState:n.persistState,switcher:e,ariaLabel:a,search:r,groups:ee,breadcrumb:i}},template:`
        <CspSidebarProvider :default-expanded="defaultExpanded" :persist-state="persistState">
          <div style="display: flex; min-height: 100vh;">
            <aside style="flex-shrink: 0; border-right: 1px solid var(--border-default-grey);">
              <CspSidebar>
                <template #logo>
                  <CspSidebarLogo />
                </template>

                <template #context>
                  <CspSidebarSwitcher
                    v-model:search="search"
                    :title="switcher.title"
                    :groups="groups"
                    :selected="switcher.selected"
                    :filter-label="switcher.filterLabel"
                    :aria-label="ariaLabel"
                  >
                    <template #leading>
                      <CspAvatar icon="ri:government-fill" />
                    </template>
                  </CspSidebarSwitcher>
                </template>

                <CspSidebarGroup>
                  <CspSidebarItem icon="ri:briefcase-line" label="Entrée active" :to="{ path: '/active' }" :is-active="true" />
                  <CspSidebarItem icon="ri:group-line" label="Deuxième entrée" :to="{ path: '/deuxieme' }" />
                </CspSidebarGroup>

                <CspSidebarGroup>
                  <CspSidebarItem icon="ri:settings-3-line" label="Troisième entrée" :to="{ path: '/troisieme' }" />
                </CspSidebarGroup>

                <template #footer>
                  <CspSidebarUser name="Prénom Nom" role="Rôle" />
                </template>
              </CspSidebar>
            </aside>

            <div style="flex: 1; min-width: 0;">
              <CspPageHeader title="Titre de la page" :breadcrumb="breadcrumb">
                <template #subtitle>
                  <p style="margin: 0; color: var(--text-mention-grey);">Sous-titre de la page</p>
                </template>
              </CspPageHeader>
            </div>
          </div>
        </CspSidebarProvider>
      `})}}var V,H,U,W,G,K,q,J,Y,X,Z,Q,$,et;function tt(){return(tt=e((()=>{m(),h(),ce(),Oe(),Le(),Me(),Ue(),Ae(),ze(),Xe(),$e(),Re(),V={title:`Compositions/Génériques/CspSidebar`,component:T,parameters:{layout:`fullscreen`,docs:{description:{component:`
Sidebar de navigation adaptée au DSFR.

## Composants

- \`CspSidebarProvider\` : contexte partagé (état, mobile, raccourcis)
- \`CspSidebar\` : panneau de navigation
- \`CspSidebarTrigger\` : bouton hamburger mobile (dans le header)
- \`CspSidebarGroup\`, \`CspSidebarItem\`, \`CspSidebarLogo\`, \`CspSidebarUser\`
- \`CspSidebarSwitcher\` : sélecteur d'espace, avec recherche facultative ; un bloc fixe quand la liste a un seul choix et aucune recherche

## Slots

- \`logo\` : en-tête, à la hauteur du fil d'Ariane de la page
- \`context\` : sous l'en-tête, à la hauteur du titre de la page (sélecteur d'espace ou d'organisme)
- défaut : entrées de navigation, groupées par \`CspSidebarGroup\`
- \`footer\` : bas de panneau (utilisateur)

## Usage

\`\`\`vue
<CspAppShell
  :navigation="navigation"
  :user-name="displayName"
  @logout="logout"
>
  <!-- contenu de page -->
</CspAppShell>
\`\`\`
        `}}},argTypes:{defaultExpanded:{control:`boolean`,description:`État initial de la sidebar (ouverte ou fermée)`},persistState:{control:`boolean`,description:`Persister l'état en cookie`}}},H=`
  <CspSidebarProvider :default-expanded="defaultExpanded" :persist-state="persistState">
    <div style="display: flex; min-height: 100vh;">
      <aside style="flex-shrink: 0; border-right: 1px solid var(--border-default-grey);">
        <CspSidebar>
          <template #logo>
            <CspSidebarLogo />
          </template>

          <CspSidebarGroup>
            <CspSidebarItem icon="ri:dashboard-line" label="Première entrée" :to="{ path: '/premiere' }" />
            <CspSidebarItem icon="ri:briefcase-line" label="Entrée active" :to="{ path: '/active' }" :is-active="true" />
          </CspSidebarGroup>

          <CspSidebarGroup>
            <CspSidebarItem icon="ri:group-line" label="Troisième entrée" :to="{ path: '/troisieme' }" />
            <CspSidebarItem icon="ri:layout-column-line" label="Quatrième entrée" :to="{ path: '/quatrieme' }" />
          </CspSidebarGroup>

          <CspSidebarGroup>
            <CspSidebarItem icon="ri:settings-3-line" label="Cinquième entrée" :to="{ path: '/cinquieme' }" />
          </CspSidebarGroup>

          <template #footer>
            <CspSidebarUser name="Prénom Nom" role="Rôle" />
          </template>
        </CspSidebar>
      </aside>

      <div style="flex: 1; min-width: 0;">
        <header style="display: flex; padding: 0.75rem 1rem; border-bottom: 1px solid var(--csp-chrome-border-color);">
          <CspSidebarTrigger />
        </header>

        <div style="padding: 2rem; max-width: 800px;">
          <h1 style="margin: 0 0 0.5rem; font-size: 1.5rem; font-weight: 600; color: var(--text-title-grey);">
            Contenu
          </h1>
          <p style="color: var(--text-mention-grey); margin: 0 0 1rem;">
            Utilisez <kbd style="padding: 0.125rem 0.375rem; border-radius: 0.25rem; background: var(--background-contrast-grey); font-family: monospace; font-size: 0.75rem;">Ctrl+B</kbd> pour toggle la sidebar.
          </p>
          <p style="color: var(--text-mention-grey); margin: 0;">
            En mode collapsed, survolez les icônes pour voir les tooltips.
          </p>
        </div>
      </div>
    </div>
  </CspSidebarProvider>
`,U={CspSidebar:Be,CspSidebarGroup:je,CspSidebarItem:Ie,CspSidebarLogo:Ve,CspSidebarProvider:T,CspSidebarTrigger:Qe,CspSidebarUser:He},W={args:{defaultExpanded:!0,persistState:!1},render:e=>({components:U,setup:()=>({defaultExpanded:e.defaultExpanded,persistState:e.persistState}),template:H})},G={args:{defaultExpanded:!1,persistState:!1},render:e=>({components:U,setup:()=>({defaultExpanded:e.defaultExpanded,persistState:e.persistState}),template:H})},K={args:{defaultExpanded:!0,persistState:!1},parameters:{viewport:{defaultViewport:`mobile1`}},render:e=>({components:U,setup:()=>({defaultExpanded:e.defaultExpanded,persistState:e.persistState}),template:H})},q={name:`Avec liens de navigation`,args:{defaultExpanded:!0,persistState:!1},parameters:{docs:{description:{story:"Navigation simulée : cliquer une entrée change la route (historique mémoire) et met à jour l'état actif en direct. Permet de tester les états actif / inactif sans câbler `is-active` à la main."}}},render:e=>({components:U,setup(){let t=ne();return{defaultExpanded:e.defaultExpanded,persistState:e.persistState,route:t,items:[{icon:`ri:dashboard-line`,label:`Première entrée`,to:`/premiere`},{icon:`ri:briefcase-line`,label:`Deuxième entrée`,to:`/deuxieme`},{icon:`ri:group-line`,label:`Troisième entrée`,to:`/troisieme`},{icon:`ri:settings-3-line`,label:`Quatrième entrée`,to:`/quatrieme`}]}},template:`
      <CspSidebarProvider :default-expanded="defaultExpanded" :persist-state="persistState">
        <div style="display: flex; min-height: 100vh;">
          <aside style="flex-shrink: 0; border-right: 1px solid var(--border-default-grey);">
            <CspSidebar>
              <template #logo>
                <CspSidebarLogo />
              </template>

              <CspSidebarGroup>
                <CspSidebarItem
                  v-for="item in items"
                  :key="item.to"
                  :icon="item.icon"
                  :label="item.label"
                  :to="item.to"
                  :is-active="route.path === item.to"
                />
              </CspSidebarGroup>
            </CspSidebar>
          </aside>

          <div style="flex: 1; min-width: 0;">
            <header style="display: flex; padding: 0.75rem 1rem; border-bottom: 1px solid var(--csp-chrome-border-color);">
              <CspSidebarTrigger />
            </header>

            <div style="padding: 2rem;">
              <p style="color: var(--text-mention-grey); margin: 0;">
                Cliquez une entrée pour naviguer. Route active :
                <code style="padding: 0.125rem 0.375rem; border-radius: 0.25rem; background: var(--background-contrast-grey); font-family: monospace;">{{ route.path }}</code>
              </p>
            </div>
          </div>
        </div>
      </CspSidebarProvider>
    `})},J={value:`atelier`,label:`Atelier des Hautes-Alpes`},Y={value:`cooperative`,label:`Coopérative des producteurs de la vallée de la Haute-Durance`},X=[J,Y,{value:`association`,label:`Association des usagers du réseau de transport`}],Z={name:`Avec sélecteur de contexte`,...B({title:Y.label,selected:Y.value,groupsFor:()=>[{label:`Changer d'espace`,options:X}]},"Le slot `context` reçoit un sélecteur d'espace ou d'organisme, à la hauteur du titre de la page ; la navigation commence sous la ligne de l'en-tête. La zone est réservée même sans contenu.")},Q={name:`Avec sélecteur de contexte et recherche`,...B({title:`Vue d'ensemble`,selected:`ensemble`,filterLabel:`Rechercher un espace`,groupsFor:e=>{let t=e.trim().toLowerCase();return t?[{options:X.filter(e=>e.label.toLowerCase().includes(t))}]:[{options:[{value:`ensemble`,label:`Vue d'ensemble`}]},{label:`Récents`,options:[J,Y]}]}},"Avec `filterLabel`, le menu commence par un champ de recherche ; le parent filtre les groupes à partir de `v-model:search`. Le sélecteur vide la recherche à la fermeture.")},$={name:`Avec un seul contexte`,...B({title:J.label,selected:J.value,groupsFor:()=>[{options:[J]}]},`Avec un seul choix et sans recherche, le sélecteur devient un bloc fixe, sans menu.`)},et=[`Default`,`Collapsed`,`Mobile`,`WithRouterLinks`,`WithContext`,`WithSearchableContext`,`WithSingleContext`],W.parameters={...W.parameters,docs:{...W.parameters?.docs,source:{originalSource:`{
  args: {
    defaultExpanded: true,
    persistState: false
  },
  render: args => ({
    components,
    setup: () => ({
      defaultExpanded: args.defaultExpanded,
      persistState: args.persistState
    }),
    template: sidebarTemplate
  })
}`,...W.parameters?.docs?.source}}},G.parameters={...G.parameters,docs:{...G.parameters?.docs,source:{originalSource:`{
  args: {
    defaultExpanded: false,
    persistState: false
  },
  render: args => ({
    components,
    setup: () => ({
      defaultExpanded: args.defaultExpanded,
      persistState: args.persistState
    }),
    template: sidebarTemplate
  })
}`,...G.parameters?.docs?.source}}},K.parameters={...K.parameters,docs:{...K.parameters?.docs,source:{originalSource:`{
  args: {
    defaultExpanded: true,
    persistState: false
  },
  parameters: {
    viewport: {
      defaultViewport: 'mobile1'
    }
  },
  render: args => ({
    components,
    setup: () => ({
      defaultExpanded: args.defaultExpanded,
      persistState: args.persistState
    }),
    template: sidebarTemplate
  })
}`,...K.parameters?.docs?.source}}},q.parameters={...q.parameters,docs:{...q.parameters?.docs,source:{originalSource:`{
  name: 'Avec liens de navigation',
  args: {
    defaultExpanded: true,
    persistState: false
  },
  parameters: {
    docs: {
      description: {
        story: 'Navigation simulée : cliquer une entrée change la route (historique mémoire) et met à jour l\\'état actif en direct. Permet de tester les états actif / inactif sans câbler \`is-active\` à la main.'
      }
    }
  },
  render: args => ({
    components,
    setup() {
      const route = useRoute();
      const items = [{
        icon: 'ri:dashboard-line',
        label: 'Première entrée',
        to: '/premiere'
      }, {
        icon: 'ri:briefcase-line',
        label: 'Deuxième entrée',
        to: '/deuxieme'
      }, {
        icon: 'ri:group-line',
        label: 'Troisième entrée',
        to: '/troisieme'
      }, {
        icon: 'ri:settings-3-line',
        label: 'Quatrième entrée',
        to: '/quatrieme'
      }];
      return {
        defaultExpanded: args.defaultExpanded,
        persistState: args.persistState,
        route,
        items
      };
    },
    template: \`
      <CspSidebarProvider :default-expanded="defaultExpanded" :persist-state="persistState">
        <div style="display: flex; min-height: 100vh;">
          <aside style="flex-shrink: 0; border-right: 1px solid var(--border-default-grey);">
            <CspSidebar>
              <template #logo>
                <CspSidebarLogo />
              </template>

              <CspSidebarGroup>
                <CspSidebarItem
                  v-for="item in items"
                  :key="item.to"
                  :icon="item.icon"
                  :label="item.label"
                  :to="item.to"
                  :is-active="route.path === item.to"
                />
              </CspSidebarGroup>
            </CspSidebar>
          </aside>

          <div style="flex: 1; min-width: 0;">
            <header style="display: flex; padding: 0.75rem 1rem; border-bottom: 1px solid var(--csp-chrome-border-color);">
              <CspSidebarTrigger />
            </header>

            <div style="padding: 2rem;">
              <p style="color: var(--text-mention-grey); margin: 0;">
                Cliquez une entrée pour naviguer. Route active :
                <code style="padding: 0.125rem 0.375rem; border-radius: 0.25rem; background: var(--background-contrast-grey); font-family: monospace;">{{ route.path }}</code>
              </p>
            </div>
          </div>
        </div>
      </CspSidebarProvider>
    \`
  })
}`,...q.parameters?.docs?.source}}},Z.parameters={...Z.parameters,docs:{...Z.parameters?.docs,source:{originalSource:`{
  name: 'Avec sélecteur de contexte',
  ...contextStory({
    title: COOPERATIVE.label,
    selected: COOPERATIVE.value,
    groupsFor: () => [{
      label: 'Changer d\\'espace',
      options: ESPACES
    }]
  }, 'Le slot \`context\` reçoit un sélecteur d\\'espace ou d\\'organisme, à la hauteur du titre de la page ; la navigation commence sous la ligne de l\\'en-tête. La zone est réservée même sans contenu.')
}`,...Z.parameters?.docs?.source}}},Q.parameters={...Q.parameters,docs:{...Q.parameters?.docs,source:{originalSource:`{
  name: 'Avec sélecteur de contexte et recherche',
  ...contextStory({
    title: 'Vue d\\'ensemble',
    selected: 'ensemble',
    filterLabel: 'Rechercher un espace',
    groupsFor: search => {
      const term = search.trim().toLowerCase();
      if (term) {
        return [{
          options: ESPACES.filter(espace => espace.label.toLowerCase().includes(term))
        }];
      }
      return [{
        options: [{
          value: 'ensemble',
          label: 'Vue d\\'ensemble'
        }]
      }, {
        label: 'Récents',
        options: [ATELIER, COOPERATIVE]
      }];
    }
  }, 'Avec \`filterLabel\`, le menu commence par un champ de recherche ; le parent filtre les groupes à partir de \`v-model:search\`. Le sélecteur vide la recherche à la fermeture.')
}`,...Q.parameters?.docs?.source}}},$.parameters={...$.parameters,docs:{...$.parameters?.docs,source:{originalSource:`{
  name: 'Avec un seul contexte',
  ...contextStory({
    title: ATELIER.label,
    selected: ATELIER.value,
    groupsFor: () => [{
      options: [ATELIER]
    }]
  }, 'Avec un seul choix et sans recherche, le sélecteur devient un bloc fixe, sans menu.')
}`,...$.parameters?.docs?.source}}}})))()}tt();export{G as Collapsed,W as Default,K as Mobile,Z as WithContext,q as WithRouterLinks,Q as WithSearchableContext,$ as WithSingleContext,et as __namedExportsOrder,V as default};