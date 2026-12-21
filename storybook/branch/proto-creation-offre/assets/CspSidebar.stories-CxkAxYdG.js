import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{A as t,F as n,G as r,I as i,M as a,Mt as o,O as s,P as ee,Vt as c,W as l,at as u,c as te,dt as ne,it as re,j as d,k as f,m as p,mt as m,o as h,pt as ie,qt as g,tt as _,ut as ae,vt as v,w as y}from"./iframe-ShMzDbAO.js";import{n as b,t as oe}from"./CspIcon-BhRy7xOQ.js";import{n as x,t as S}from"./_plugin-vue_export-helper-BeaddzQ0.js";import{n as se,t as ce}from"./CspAvatar-Cru7sN77.js";import{a as C,c as le,i as ue,l as de,n as fe,o as pe,r as me,s as he,t as ge}from"./ListboxItem-DxALzcHc.js";import{E as _e,T as ve,n as ye,t as be}from"./useForwardExpose-D9j7-zpZ.js";import{n as w,t as T}from"./Primitive-DrV935z3.js";import{n as xe,t as Se}from"./useId-Dq73vUW5.js";import{n as Ce,t as we}from"./CspPopover-C-JNoFKc.js";import{n as Te,t as Ee}from"./CspButton-CGN-f0Zd.js";import{n as De,t as Oe}from"./CspPageHeader-D-mUE9Iu.js";import{a as E,c as ke,d as Ae,f as je,g as Me,h as Ne,i as Pe,l as Fe,m as Ie,n as Le,o as Re,p as ze,r as D,s as Be,t as Ve,u as He}from"./CspSidebarUser-BvBtR0dj.js";var O,k,A;function j(){return(j=e((()=>{_e(),Se(),w(),p(),[O,k]=ve(`ListboxGroup`),A=i({__name:`ListboxGroup`,props:{asChild:{type:Boolean,required:!1},as:{type:null,required:!1}},setup(e){let n=e,i=xe(void 0,`reka-listbox-group`);return k({id:i}),(e,a)=>(_(),t(c(T),r({role:`group`},n,{"aria-labelledby":c(i)}),{default:v(()=>[u(e.$slots,`default`)]),_:3},16,[`aria-labelledby`]))}})})))()}var M;function N(){return(N=e((()=>{w(),j(),p(),M=i({__name:`ListboxGroupLabel`,props:{for:{type:String,required:!1},asChild:{type:Boolean,required:!1},as:{type:null,required:!1,default:`div`}},setup(e){let n=e,i=O({id:``});return(e,a)=>(_(),t(c(T),r(n,{id:c(i).id}),{default:v(()=>[u(e.$slots,`default`)]),_:3},16,[`id`]))}})})))()}var P;function Ue(){return(Ue=e((()=>{be(),w(),fe(),p(),P=i({__name:`ListboxItemIndicator`,props:{asChild:{type:Boolean,required:!1},as:{type:null,required:!1,default:`span`}},setup(e){let n=e;ye();let i=me();return(e,a)=>c(i).isSelected.value?(_(),t(c(T),r({key:0,"aria-hidden":`true`},n),{default:v(()=>[u(e.$slots,`default`)]),_:3},16)):d(`v-if`,!0)}})})))()}var F,I,We,Ge,Ke,qe,Je,L;function Ye(){return(Ye=e((()=>{p(),he(),C(),j(),N(),fe(),Ue(),de(),b(),Ce(),Pe(),F={class:`csp-sidebar-switcher__filter`},I=[`for`],We={class:`csp-sidebar-switcher__filter-field`},Ge={key:0,class:`csp-sidebar-switcher__separator`,"aria-hidden":`true`},Ke={class:`csp-sidebar-switcher__option-text`},qe={key:0,class:`csp-sidebar-switcher__option-description`},Je={class:`csp-sidebar-switcher__empty`,role:`status`},L=i({inheritAttrs:!1,__name:`CspSidebarSwitcher`,props:l({title:{},groups:{},selected:{default:null},filterLabel:{default:void 0},filterPlaceholder:{default:void 0},emptyLabel:{default:`Aucun résultat`}},{search:{default:``},searchModifiers:{}}),emits:l([`select`],[`update:search`]),setup(e,{emit:i}){let l=e,te=i,p=ne(e,`search`),h=o(!1),b=ae(),x=s(()=>l.groups.filter(e=>e.options.length>0)),S=s(()=>x.value.reduce((e,t)=>e+t.options.length,0)),se=s(()=>!l.filterLabel&&S.value<=1),ce=s(()=>h.value&&S.value===0?l.emptyLabel:``);m(h,e=>{e||(p.value=``)});let C=ie(`listbox`);m(()=>l.groups,()=>{p.value&&C.value?.highlightFirstItem()});function de(e){h.value=!1,te(`select`,e)}return(i,o)=>se.value?(_(),t(D,{key:0,static:``,title:e.title},{leading:v(()=>[u(i.$slots,`leading`,{},void 0,!0)]),_:3},8,[`title`])):(_(),t(we,{key:1,open:h.value,"onUpdate:open":o[1]||=e=>h.value=e,side:`bottom`,align:`start`,padding:`menu`,"collision-padding":0},{trigger:v(()=>[n(D,r({title:e.title},i.$attrs),{leading:v(()=>[u(i.$slots,`leading`,{},void 0,!0)]),_:3},16,[`title`])]),default:v(()=>[n(c(le),{ref_key:`listbox`,ref:C,class:`csp-sidebar-switcher`,"model-value":e.selected??void 0,"highlight-on-hover":``},{default:v(()=>[e.filterLabel?(_(),a(y,{key:0},[f(`div`,F,[f(`label`,{for:c(b),class:`csp-sidebar-switcher__label`},g(e.filterLabel),9,I),f(`span`,We,[n(oe,{name:`ri:search-line`,class:`csp-sidebar-switcher__filter-icon`,"aria-hidden":`true`}),n(c(ue),{id:c(b),modelValue:p.value,"onUpdate:modelValue":o[0]||=e=>p.value=e,type:`search`,autocomplete:`off`,class:`csp-sidebar-switcher__filter-input`,placeholder:e.filterPlaceholder,"auto-focus":``},null,8,[`id`,`modelValue`,`placeholder`])])]),o[2]||=f(`div`,{class:`csp-sidebar-switcher__separator`,"aria-hidden":`true`},null,-1)],64)):d(``,!0),n(c(pe),{class:`csp-sidebar-switcher__content`},{default:v(()=>[(_(!0),a(y,null,re(x.value,(e,r)=>(_(),a(y,{key:e.label??r},[r>0?(_(),a(`div`,Ge)):d(``,!0),n(c(A),null,{default:v(()=>[e.label?(_(),t(c(M),{key:0,class:`csp-sidebar-switcher__label csp-sidebar-switcher__group-label`},{default:v(()=>[ee(g(e.label),1)]),_:2},1024)):d(``,!0),(_(!0),a(y,null,re(e.options,e=>(_(),t(c(ge),{key:e.value,value:e.value,class:`csp-sidebar-switcher__option`,onSelect:t=>de(e.value)},{default:v(()=>[f(`span`,Ke,[f(`span`,null,g(e.label),1),e.description?(_(),a(`span`,qe,g(e.description),1)):d(``,!0)]),n(c(P),{class:`csp-sidebar-switcher__option-indicator`},{default:v(()=>[n(oe,{name:`ri:check-line`})]),_:1})]),_:2},1032,[`value`,`onSelect`]))),128))]),_:2},1024)],64))),128))]),_:1}),f(`p`,Je,g(ce.value),1)]),_:1},8,[`model-value`])]),_:3},8,[`open`]))}})})))()}var Xe;function Ze(){return(Ze=e((()=>{Ye(),x(),Xe=S(L,[[`__scopeId`,`data-v-6b439f60`]]),L.__docgenInfo=Object.assign({displayName:L.name??L.__name},{exportName:`default`,displayName:`CspSidebarSwitcher`,type:1,props:[{name:`title`,global:!1,description:``,tags:[],required:!0,type:`string`,schema:`string`,declarations:[]},{name:`groups`,global:!1,description:``,tags:[],required:!0,type:`CspSidebarSwitcherGroup[]`,schema:{kind:`array`,type:`CspSidebarSwitcherGroup[]`},declarations:[]},{name:`selected`,global:!1,default:`null`,description:``,tags:[],required:!1,type:`string | null | undefined`,schema:{kind:`enum`,type:`string | null | undefined`,schema:[`undefined`,`null`,`string`]},declarations:[]},{name:`filterLabel`,global:!1,default:`undefined`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`filterPlaceholder`,global:!1,default:`undefined`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`emptyLabel`,global:!1,default:`"Aucun résultat"`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`search`,global:!1,default:`""`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`key`,global:!0,description:``,tags:[],required:!1,type:`PropertyKey | undefined`,schema:{kind:`enum`,type:`PropertyKey | undefined`,schema:[`undefined`,`string`,`number`,`symbol`]},declarations:[]},{name:`ref`,global:!0,description:``,tags:[],required:!1,type:`VNodeRef | undefined`,schema:{kind:`enum`,type:`VNodeRef | undefined`,schema:[`undefined`,`string`,`Ref<any, any>`,{kind:`event`,type:`(ref: Element | ComponentPublicInstance<{}, {}, {}, {}, {}, {}, {}, {}, false, ComponentOptionsBase<any, any, any, any, any, any, any, any, any, {}, {}, string, {}, {}, {}, string, ComponentProvideOptions>, ... 4 more ..., any> | null, refs: Record<...>): void`}]},declarations:[]},{name:`ref_for`,global:!0,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`ref_key`,global:!0,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`onVue:beforeMount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:mounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:beforeUpdate`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:updated`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:beforeUnmount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:unmounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`class`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]},{name:`style`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]}],events:[{name:`update:search`,description:``,tags:[],type:`[value: string]`,signature:`(event: "update:search", value: string): void`,schema:[`string`],declarations:[]},{name:`select`,description:``,tags:[],type:`[value: string]`,signature:`(event: "select", value: string): void`,schema:[`string`],declarations:[]}],slots:[{name:`leading`,type:`{}`,description:``,tags:[],schema:{kind:`object`,type:`{}`},declarations:[]}],exposed:[],sourceFiles:`/home/runner/work/csplab/csplab/src/web/frontend/src/components/layout/CspSidebar/CspSidebarSwitcher.vue`})})))()}var R;function Qe(){return(Qe=e((()=>{p(),Te(),Ne(),R=i({__name:`CspSidebarTrigger`,setup(e){let{toggle:n,isMobile:r}=Me();return(e,i)=>c(r)?(_(),t(Ee,{key:0,variant:`tertiary-no-outline`,size:`sm`,icon:`ri:menu-line`,"aria-label":`Ouvrir le menu`,onClick:c(n)},null,8,[`onClick`])):d(``,!0)}})})))()}var $e;function et(){return(et=e((()=>{Qe(),$e=R,R.__docgenInfo=Object.assign({displayName:R.name??R.__name},{exportName:`default`,displayName:`CspSidebarTrigger`,type:1,props:[{name:`key`,global:!0,description:``,tags:[],required:!1,type:`PropertyKey | undefined`,schema:{kind:`enum`,type:`PropertyKey | undefined`,schema:[`undefined`,`string`,`number`,`symbol`]},declarations:[]},{name:`ref`,global:!0,description:``,tags:[],required:!1,type:`VNodeRef | undefined`,schema:{kind:`enum`,type:`VNodeRef | undefined`,schema:[`undefined`,`string`,`Ref<any, any>`,{kind:`event`,type:`(ref: Element | ComponentPublicInstance<{}, {}, {}, {}, {}, {}, {}, {}, false, ComponentOptionsBase<any, any, any, any, any, any, any, any, any, {}, {}, string, {}, {}, {}, string, ComponentProvideOptions>, ... 4 more ..., any> | null, refs: Record<...>): void`}]},declarations:[]},{name:`ref_for`,global:!0,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`ref_key`,global:!0,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`onVue:beforeMount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:mounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:beforeUpdate`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:updated`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:beforeUnmount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:unmounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`class`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]},{name:`style`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]}],events:[],slots:[],exposed:[],sourceFiles:`/home/runner/work/csplab/csplab/src/web/frontend/src/components/layout/CspSidebar/CspSidebarTrigger.vue`})})))()}function z(e,t){return{args:{defaultExpanded:!0,persistState:!1},parameters:{docs:{description:{story:t}}},render:t=>({components:{...H,CspAvatar:ce,CspSidebarSwitcher:Xe,CspPageHeader:Oe},setup(){let n=o(``),r=s(()=>e.groupsFor(n.value)),i=[{label:`Accueil`,to:`/`},{label:`Page`}],a=`${e.title}. Changer d'espace`;return{defaultExpanded:t.defaultExpanded,persistState:t.persistState,switcher:e,ariaLabel:a,search:n,groups:r,breadcrumb:i}},template:`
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
      `})}}var B,V,H,U,W,G,K,q,J,Y,X,Z,Q,tt;function $(){return($=e((()=>{p(),h(),se(),De(),Ie(),je(),He(),ke(),Re(),Ze(),et(),Le(),B={title:`Compositions/Génériques/CspSidebar`,component:E,parameters:{layout:`fullscreen`,docs:{description:{component:`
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
        `}}},argTypes:{defaultExpanded:{control:`boolean`,description:`État initial de la sidebar (ouverte ou fermée)`},persistState:{control:`boolean`,description:`Persister l'état en cookie`}}},V=`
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
          <h1 style="margin: 0 0 0.5rem; font-size: 1.5rem; font-weight: var(--csp-font-weight-bold); color: var(--text-title-grey);">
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
`,H={CspSidebar:ze,CspSidebarGroup:Ae,CspSidebarItem:Fe,CspSidebarLogo:Be,CspSidebarProvider:E,CspSidebarTrigger:$e,CspSidebarUser:Ve},U={args:{defaultExpanded:!0,persistState:!1},render:e=>({components:H,setup:()=>({defaultExpanded:e.defaultExpanded,persistState:e.persistState}),template:V})},W={args:{defaultExpanded:!1,persistState:!1},render:e=>({components:H,setup:()=>({defaultExpanded:e.defaultExpanded,persistState:e.persistState}),template:V})},G={args:{defaultExpanded:!0,persistState:!1},parameters:{viewport:{defaultViewport:`mobile1`}},render:e=>({components:H,setup:()=>({defaultExpanded:e.defaultExpanded,persistState:e.persistState}),template:V})},K={name:`Avec liens de navigation`,args:{defaultExpanded:!0,persistState:!1},parameters:{docs:{description:{story:"Navigation simulée : cliquer une entrée change la route (historique mémoire) et met à jour l'état actif en direct. Permet de tester les états actif / inactif sans câbler `is-active` à la main."}}},render:e=>({components:H,setup(){let t=te();return{defaultExpanded:e.defaultExpanded,persistState:e.persistState,route:t,items:[{icon:`ri:dashboard-line`,label:`Première entrée`,to:`/premiere`},{icon:`ri:briefcase-line`,label:`Deuxième entrée`,to:`/deuxieme`},{icon:`ri:group-line`,label:`Troisième entrée`,to:`/troisieme`},{icon:`ri:settings-3-line`,label:`Quatrième entrée`,to:`/quatrieme`}]}},template:`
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
    `})},q={value:`atelier`,label:`Atelier des Hautes-Alpes`},J={value:`cooperative`,label:`Coopérative des producteurs de la vallée de la Haute-Durance`},Y=[q,J,{value:`association`,label:`Association des usagers du réseau de transport`}],X={name:`Avec sélecteur de contexte`,...z({title:J.label,selected:J.value,groupsFor:()=>[{label:`Changer d'espace`,options:Y}]},"Le slot `context` reçoit un sélecteur d'espace ou d'organisme, à la hauteur du titre de la page ; la navigation commence sous la ligne de l'en-tête. La zone est réservée même sans contenu.")},Z={name:`Avec sélecteur de contexte et recherche`,...z({title:`Vue d'ensemble`,selected:`ensemble`,filterLabel:`Rechercher un espace`,groupsFor:e=>{let t=e.trim().toLowerCase();return t?[{options:Y.filter(e=>e.label.toLowerCase().includes(t))}]:[{options:[{value:`ensemble`,label:`Vue d'ensemble`}]},{label:`Récents`,options:[q,J]}]}},"Avec `filterLabel`, le menu commence par un champ de recherche ; le parent filtre les groupes à partir de `v-model:search`. Le sélecteur vide la recherche à la fermeture.")},Q={name:`Avec un seul contexte`,...z({title:q.label,selected:q.value,groupsFor:()=>[{options:[q]}]},`Avec un seul choix et sans recherche, le sélecteur devient un bloc fixe, sans menu.`)},tt=[`Default`,`Collapsed`,`Mobile`,`WithRouterLinks`,`WithContext`,`WithSearchableContext`,`WithSingleContext`],U.parameters={...U.parameters,docs:{...U.parameters?.docs,source:{originalSource:`{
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
}`,...U.parameters?.docs?.source}}},W.parameters={...W.parameters,docs:{...W.parameters?.docs,source:{originalSource:`{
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
}`,...W.parameters?.docs?.source}}},G.parameters={...G.parameters,docs:{...G.parameters?.docs,source:{originalSource:`{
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
}`,...G.parameters?.docs?.source}}},K.parameters={...K.parameters,docs:{...K.parameters?.docs,source:{originalSource:`{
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
}`,...K.parameters?.docs?.source}}},X.parameters={...X.parameters,docs:{...X.parameters?.docs,source:{originalSource:`{
  name: 'Avec sélecteur de contexte',
  ...contextStory({
    title: COOPERATIVE.label,
    selected: COOPERATIVE.value,
    groupsFor: () => [{
      label: 'Changer d\\'espace',
      options: ESPACES
    }]
  }, 'Le slot \`context\` reçoit un sélecteur d\\'espace ou d\\'organisme, à la hauteur du titre de la page ; la navigation commence sous la ligne de l\\'en-tête. La zone est réservée même sans contenu.')
}`,...X.parameters?.docs?.source}}},Z.parameters={...Z.parameters,docs:{...Z.parameters?.docs,source:{originalSource:`{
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
}`,...Z.parameters?.docs?.source}}},Q.parameters={...Q.parameters,docs:{...Q.parameters?.docs,source:{originalSource:`{
  name: 'Avec un seul contexte',
  ...contextStory({
    title: ATELIER.label,
    selected: ATELIER.value,
    groupsFor: () => [{
      options: [ATELIER]
    }]
  }, 'Avec un seul choix et sans recherche, le sélecteur devient un bloc fixe, sans menu.')
}`,...Q.parameters?.docs?.source}}}})))()}$();export{W as Collapsed,U as Default,G as Mobile,X as WithContext,K as WithRouterLinks,Z as WithSearchableContext,Q as WithSingleContext,tt as __namedExportsOrder,B as default};