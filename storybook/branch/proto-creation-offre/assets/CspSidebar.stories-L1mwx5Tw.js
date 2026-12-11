import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{A as t,E as n,I as r,K as i,L as a,M as o,N as s,P as c,Pt as l,R as u,Ut as d,Yt as f,bt as p,c as ee,ft as te,gt as m,ht as ne,j as h,m as g,o as _,ot as re,pt as ie,q as v,rt as y,st as b}from"./iframe-DPwnOxIO.js";import{n as x,t as ae}from"./CspIcon-BoaXQgEY.js";import{n as S,t as C}from"./_plugin-vue_export-helper-BeaddzQ0.js";import{n as oe,t as se}from"./CspAvatar-DLdwnLyg.js";import{a as w,c as ce,i as le,l as ue,n as de,o as fe,r as pe,s as me,t as he}from"./ListboxItem-Bz8B2Tgg.js";import{E as ge,T as _e,n as ve,t as ye}from"./useForwardExpose-CQIjmInH.js";import{n as T,t as E}from"./Primitive-D1GROYbZ.js";import{n as be,t as xe}from"./useId-VAOEIZBC.js";import{n as Se,t as Ce}from"./CspPopover-CkUJAkMn.js";import{n as we,t as Te}from"./CspButton-rcZBzfNF.js";import{n as Ee,t as De}from"./CspPageHeader-2TQrNXRf.js";import{a as D,c as Oe,d as ke,f as Ae,g as je,h as Me,i as Ne,l as Pe,m as Fe,n as Ie,o as Le,p as Re,r as O,s as ze,t as Be,u as Ve}from"./CspSidebarUser-BwCvI9Ym.js";var k,A,j;function M(){return(M=e((()=>{ge(),xe(),T(),g(),[k,A]=_e(`ListboxGroup`),j=u({__name:`ListboxGroup`,props:{asChild:{type:Boolean,required:!1},as:{type:null,required:!1}},setup(e){let t=e,n=be(void 0,`reka-listbox-group`);return A({id:n}),(e,r)=>(y(),o(d(E),v({role:`group`},t,{"aria-labelledby":d(n)}),{default:p(()=>[b(e.$slots,`default`)]),_:3},16,[`aria-labelledby`]))}})})))()}var N;function P(){return(P=e((()=>{T(),M(),g(),N=u({__name:`ListboxGroupLabel`,props:{for:{type:String,required:!1},asChild:{type:Boolean,required:!1},as:{type:null,required:!1,default:`div`}},setup(e){let t=e,n=k({id:``});return(e,r)=>(y(),o(d(E),v(t,{id:d(n).id}),{default:p(()=>[b(e.$slots,`default`)]),_:3},16,[`id`]))}})})))()}var F;function I(){return(I=e((()=>{ye(),T(),de(),g(),F=u({__name:`ListboxItemIndicator`,props:{asChild:{type:Boolean,required:!1},as:{type:null,required:!1,default:`span`}},setup(e){let t=e;ve();let n=pe();return(e,r)=>d(n).isSelected.value?(y(),o(d(E),v({key:0,"aria-hidden":`true`},t),{default:p(()=>[b(e.$slots,`default`)]),_:3},16)):s(`v-if`,!0)}})})))()}var L,He,Ue,We,Ge,Ke,qe,R;function Je(){return(Je=e((()=>{g(),me(),w(),M(),P(),de(),I(),ue(),x(),Se(),Ne(),L={class:`csp-sidebar-switcher__filter`},He=[`for`],Ue={class:`csp-sidebar-switcher__filter-field`},We={key:0,class:`csp-sidebar-switcher__separator`,"aria-hidden":`true`},Ge={class:`csp-sidebar-switcher__option-text`},Ke={key:0,class:`csp-sidebar-switcher__option-description`},qe={class:`csp-sidebar-switcher__empty`,role:`status`},R=u({inheritAttrs:!1,__name:`CspSidebarSwitcher`,props:i({title:{},groups:{},selected:{default:null},filterLabel:{default:void 0},filterPlaceholder:{default:void 0},emptyLabel:{default:`Aucun résultat`}},{search:{default:``},searchModifiers:{}}),emits:i([`select`],[`update:search`]),setup(e,{emit:i}){let u=e,ee=i,g=ie(e,`search`),_=l(!1),x=te(),S=t(()=>u.groups.filter(e=>e.options.length>0)),C=t(()=>S.value.reduce((e,t)=>e+t.options.length,0)),oe=t(()=>!u.filterLabel&&C.value<=1),se=t(()=>_.value&&C.value===0?u.emptyLabel:``);m(_,e=>{e||(g.value=``)});let w=ne(`listbox`);m(()=>u.groups,()=>{g.value&&w.value?.highlightFirstItem()});function ue(e){_.value=!1,ee(`select`,e)}return(t,i)=>oe.value?(y(),o(O,{key:0,static:``,title:e.title},{leading:p(()=>[b(t.$slots,`leading`,{},void 0,!0)]),_:3},8,[`title`])):(y(),o(Ce,{key:1,open:_.value,"onUpdate:open":i[1]||=e=>_.value=e,side:`bottom`,align:`start`,padding:`menu`,"collision-padding":0},{trigger:p(()=>[a(O,v({title:e.title},t.$attrs),{leading:p(()=>[b(t.$slots,`leading`,{},void 0,!0)]),_:3},16,[`title`])]),default:p(()=>[a(d(ce),{ref_key:`listbox`,ref:w,class:`csp-sidebar-switcher`,"model-value":e.selected??void 0,"highlight-on-hover":``},{default:p(()=>[e.filterLabel?(y(),c(n,{key:0},[h(`div`,L,[h(`label`,{for:d(x),class:`csp-sidebar-switcher__label`},f(e.filterLabel),9,He),h(`span`,Ue,[a(ae,{name:`ri:search-line`,class:`csp-sidebar-switcher__filter-icon`,"aria-hidden":`true`}),a(d(le),{id:d(x),modelValue:g.value,"onUpdate:modelValue":i[0]||=e=>g.value=e,type:`search`,autocomplete:`off`,class:`csp-sidebar-switcher__filter-input`,placeholder:e.filterPlaceholder,"auto-focus":``},null,8,[`id`,`modelValue`,`placeholder`])])]),i[2]||=h(`div`,{class:`csp-sidebar-switcher__separator`,"aria-hidden":`true`},null,-1)],64)):s(``,!0),a(d(fe),{class:`csp-sidebar-switcher__content`},{default:p(()=>[(y(!0),c(n,null,re(S.value,(e,t)=>(y(),c(n,{key:e.label??t},[t>0?(y(),c(`div`,We)):s(``,!0),a(d(j),null,{default:p(()=>[e.label?(y(),o(d(N),{key:0,class:`csp-sidebar-switcher__label csp-sidebar-switcher__group-label`},{default:p(()=>[r(f(e.label),1)]),_:2},1024)):s(``,!0),(y(!0),c(n,null,re(e.options,e=>(y(),o(d(he),{key:e.value,value:e.value,class:`csp-sidebar-switcher__option`,onSelect:t=>ue(e.value)},{default:p(()=>[h(`span`,Ge,[h(`span`,null,f(e.label),1),e.description?(y(),c(`span`,Ke,f(e.description),1)):s(``,!0)]),a(d(F),{class:`csp-sidebar-switcher__option-indicator`},{default:p(()=>[a(ae,{name:`ri:check-line`})]),_:1})]),_:2},1032,[`value`,`onSelect`]))),128))]),_:2},1024)],64))),128))]),_:1}),h(`p`,qe,f(se.value),1)]),_:1},8,[`model-value`])]),_:3},8,[`open`]))}})})))()}var Ye;function Xe(){return(Xe=e((()=>{Je(),S(),Ye=C(R,[[`__scopeId`,`data-v-6b439f60`]]),R.__docgenInfo=Object.assign({displayName:R.name??R.__name},{exportName:`default`,displayName:`CspSidebarSwitcher`,type:1,props:[{name:`title`,global:!1,description:``,tags:[],required:!0,type:`string`,schema:`string`,declarations:[]},{name:`groups`,global:!1,description:``,tags:[],required:!0,type:`CspSidebarSwitcherGroup[]`,schema:{kind:`array`,type:`CspSidebarSwitcherGroup[]`},declarations:[]},{name:`selected`,global:!1,default:`null`,description:``,tags:[],required:!1,type:`string | null | undefined`,schema:{kind:`enum`,type:`string | null | undefined`,schema:[`undefined`,`null`,`string`]},declarations:[]},{name:`filterLabel`,global:!1,default:`undefined`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`filterPlaceholder`,global:!1,default:`undefined`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`emptyLabel`,global:!1,default:`"Aucun résultat"`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`search`,global:!1,default:`""`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`key`,global:!0,description:``,tags:[],required:!1,type:`PropertyKey | undefined`,schema:{kind:`enum`,type:`PropertyKey | undefined`,schema:[`undefined`,`string`,`number`,`symbol`]},declarations:[]},{name:`ref`,global:!0,description:``,tags:[],required:!1,type:`VNodeRef | undefined`,schema:{kind:`enum`,type:`VNodeRef | undefined`,schema:[`undefined`,`string`,`Ref<any, any>`,{kind:`event`,type:`(ref: Element | ComponentPublicInstance<{}, {}, {}, {}, {}, {}, {}, {}, false, ComponentOptionsBase<any, any, any, any, any, any, any, any, any, {}, {}, string, {}, {}, {}, string, ComponentProvideOptions>, ... 4 more ..., any> | null, refs: Record<...>): void`}]},declarations:[]},{name:`ref_for`,global:!0,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`ref_key`,global:!0,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`onVue:beforeMount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:mounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:beforeUpdate`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:updated`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:beforeUnmount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:unmounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`class`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]},{name:`style`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]}],events:[{name:`update:search`,description:``,tags:[],type:`[value: string]`,signature:`(event: "update:search", value: string): void`,schema:[`string`],declarations:[]},{name:`select`,description:``,tags:[],type:`[value: string]`,signature:`(event: "select", value: string): void`,schema:[`string`],declarations:[]}],slots:[{name:`leading`,type:`{}`,description:``,tags:[],schema:{kind:`object`,type:`{}`},declarations:[]}],exposed:[],sourceFiles:`/home/runner/work/csplab/csplab/src/web/frontend/src/components/layout/CspSidebar/CspSidebarSwitcher.vue`})})))()}var z;function Ze(){return(Ze=e((()=>{g(),we(),Me(),z=u({__name:`CspSidebarTrigger`,setup(e){let{toggle:t,isMobile:n}=je();return(e,r)=>d(n)?(y(),o(Te,{key:0,variant:`tertiary-no-outline`,size:`sm`,icon:`ri:menu-line`,"aria-label":`Ouvrir le menu`,onClick:d(t)},null,8,[`onClick`])):s(``,!0)}})})))()}var Qe;function $e(){return($e=e((()=>{Ze(),Qe=z,z.__docgenInfo=Object.assign({displayName:z.name??z.__name},{exportName:`default`,displayName:`CspSidebarTrigger`,type:1,props:[{name:`key`,global:!0,description:``,tags:[],required:!1,type:`PropertyKey | undefined`,schema:{kind:`enum`,type:`PropertyKey | undefined`,schema:[`undefined`,`string`,`number`,`symbol`]},declarations:[]},{name:`ref`,global:!0,description:``,tags:[],required:!1,type:`VNodeRef | undefined`,schema:{kind:`enum`,type:`VNodeRef | undefined`,schema:[`undefined`,`string`,`Ref<any, any>`,{kind:`event`,type:`(ref: Element | ComponentPublicInstance<{}, {}, {}, {}, {}, {}, {}, {}, false, ComponentOptionsBase<any, any, any, any, any, any, any, any, any, {}, {}, string, {}, {}, {}, string, ComponentProvideOptions>, ... 4 more ..., any> | null, refs: Record<...>): void`}]},declarations:[]},{name:`ref_for`,global:!0,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`ref_key`,global:!0,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`onVue:beforeMount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:mounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:beforeUpdate`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:updated`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:beforeUnmount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:unmounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`class`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]},{name:`style`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]}],events:[],slots:[],exposed:[],sourceFiles:`/home/runner/work/csplab/csplab/src/web/frontend/src/components/layout/CspSidebar/CspSidebarTrigger.vue`})})))()}function B(e,n){return{args:{defaultExpanded:!0,persistState:!1},parameters:{docs:{description:{story:n}}},render:n=>({components:{...U,CspAvatar:se,CspSidebarSwitcher:Ye,CspPageHeader:De},setup(){let r=l(``),i=t(()=>e.groupsFor(r.value)),a=[{label:`Accueil`,to:`/`},{label:`Page`}],o=`${e.title}. Changer d'espace`;return{defaultExpanded:n.defaultExpanded,persistState:n.persistState,switcher:e,ariaLabel:o,search:r,groups:i,breadcrumb:a}},template:`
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
      `})}}var V,H,U,W,G,K,q,J,Y,X,Z,Q,$,et;function tt(){return(tt=e((()=>{g(),_(),oe(),Ee(),Fe(),Ae(),Ve(),Oe(),Le(),Xe(),$e(),Ie(),V={title:`Compositions/Génériques/CspSidebar`,component:D,parameters:{layout:`fullscreen`,docs:{description:{component:`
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
`,U={CspSidebar:Re,CspSidebarGroup:ke,CspSidebarItem:Pe,CspSidebarLogo:ze,CspSidebarProvider:D,CspSidebarTrigger:Qe,CspSidebarUser:Be},W={args:{defaultExpanded:!0,persistState:!1},render:e=>({components:U,setup:()=>({defaultExpanded:e.defaultExpanded,persistState:e.persistState}),template:H})},G={args:{defaultExpanded:!1,persistState:!1},render:e=>({components:U,setup:()=>({defaultExpanded:e.defaultExpanded,persistState:e.persistState}),template:H})},K={args:{defaultExpanded:!0,persistState:!1},parameters:{viewport:{defaultViewport:`mobile1`}},render:e=>({components:U,setup:()=>({defaultExpanded:e.defaultExpanded,persistState:e.persistState}),template:H})},q={name:`Avec liens de navigation`,args:{defaultExpanded:!0,persistState:!1},parameters:{docs:{description:{story:"Navigation simulée : cliquer une entrée change la route (historique mémoire) et met à jour l'état actif en direct. Permet de tester les états actif / inactif sans câbler `is-active` à la main."}}},render:e=>({components:U,setup(){let t=ee();return{defaultExpanded:e.defaultExpanded,persistState:e.persistState,route:t,items:[{icon:`ri:dashboard-line`,label:`Première entrée`,to:`/premiere`},{icon:`ri:briefcase-line`,label:`Deuxième entrée`,to:`/deuxieme`},{icon:`ri:group-line`,label:`Troisième entrée`,to:`/troisieme`},{icon:`ri:settings-3-line`,label:`Quatrième entrée`,to:`/quatrieme`}]}},template:`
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