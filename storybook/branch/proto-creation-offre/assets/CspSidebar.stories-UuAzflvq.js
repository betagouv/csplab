import{n as e}from"./rolldown-runtime-sJBDdmOt.js";import{A as t,F as n,G as r,I as i,K as a,L as o,M as s,Mt as c,N as l,T as u,Vt as d,at as f,d as ee,dt as te,ft as ne,ht as p,j as m,k as h,mt as re,nt as g,ot as _,p as v,qt as y,s as b,yt as x}from"./iframe-BZ1VlIJI.js";import{n as S,t as ie}from"./CspIcon-Dj5WjbSJ.js";import{n as C,t as w}from"./_plugin-vue_export-helper-ktEZWxTd.js";import{n as ae,t as oe}from"./CspAvatar-B2WztoP2.js";import{a as T,c as se,i as ce,l as le,n as ue,o as de,r as fe,s as pe,t as me}from"./ListboxItem-C15LXv-x.js";import{E as he,T as ge,n as _e,t as ve}from"./useForwardExpose-CsfOZWYe.js";import{n as E,t as D}from"./Primitive-DdtnqSE6.js";import{n as ye,t as be}from"./useId-BoQ5xec2.js";import{n as xe,t as Se}from"./CspPopover-CYHLb9D-.js";import{n as Ce,t as we}from"./CspButton-D6HdBrKf.js";import{n as Te,t as Ee}from"./CspPageHeader-Sm1hKQiu.js";import{_ as De,c as O,d as Oe,f as ke,g as Ae,h as je,l as Me,m as Ne,n as Pe,o as k,p as Fe,s as Ie,t as Le,u as Re,v as ze,y as Be}from"./CspSidebarUser-Cc_mqnaN.js";var A,j,M;function N(){return(N=e((()=>{he(),be(),E(),v(),[A,j]=ge(`ListboxGroup`),M=o({__name:`ListboxGroup`,props:{asChild:{type:Boolean,required:!1},as:{type:null,required:!1}},setup(e){let t=e,n=ye(void 0,`reka-listbox-group`);return j({id:n}),(e,r)=>(g(),m(d(D),a({role:`group`},t,{"aria-labelledby":d(n)}),{default:x(()=>[_(e.$slots,`default`)]),_:3},16,[`aria-labelledby`]))}})})))()}var P;function F(){return(F=e((()=>{E(),N(),v(),P=o({__name:`ListboxGroupLabel`,props:{for:{type:String,required:!1},asChild:{type:Boolean,required:!1},as:{type:null,required:!1,default:`div`}},setup(e){let t=e,n=A({id:``});return(e,r)=>(g(),m(d(D),a(t,{id:d(n).id}),{default:x(()=>[_(e.$slots,`default`)]),_:3},16,[`id`]))}})})))()}var I;function L(){return(L=e((()=>{ve(),E(),ue(),v(),I=o({__name:`ListboxItemIndicator`,props:{asChild:{type:Boolean,required:!1},as:{type:null,required:!1,default:`span`}},setup(e){let t=e;_e();let n=fe();return(e,r)=>d(n).isSelected.value?(g(),m(d(D),a({key:0,"aria-hidden":`true`},t),{default:x(()=>[_(e.$slots,`default`)]),_:3},16)):s(`v-if`,!0)}})})))()}var Ve,He,Ue,We,Ge,Ke,qe,R;function Je(){return(Je=e((()=>{v(),pe(),T(),N(),F(),ue(),L(),le(),S(),xe(),Ie(),Ve={class:`csp-sidebar-switcher__filter`},He=[`for`],Ue={class:`csp-sidebar-switcher__filter-field`},We={key:0,class:`csp-sidebar-switcher__separator`,"aria-hidden":`true`},Ge={class:`csp-sidebar-switcher__option-text`},Ke={key:0,class:`csp-sidebar-switcher__option-description`},qe={class:`csp-sidebar-switcher__empty`,role:`status`},R=o({inheritAttrs:!1,__name:`CspSidebarSwitcher`,props:r({title:{},groups:{},selected:{default:null},filterLabel:{default:void 0},filterPlaceholder:{default:void 0},emptyLabel:{default:`Aucun résultat`}},{search:{default:``},searchModifiers:{}}),emits:r([`select`],[`update:search`]),setup(e,{emit:r}){let o=e,ee=r,v=ne(e,`search`),b=c(!1),S=te(),C=h(()=>o.groups.filter(e=>e.options.length>0)),w=h(()=>C.value.reduce((e,t)=>e+t.options.length,0)),ae=h(()=>!o.filterLabel&&w.value<=1),oe=h(()=>b.value&&w.value===0?o.emptyLabel:``);p(b,e=>{e||(v.value=``)});let T=re(`listbox`);p(()=>o.groups,()=>{v.value&&T.value?.highlightFirstItem()});function le(e){b.value=!1,ee(`select`,e)}return(r,o)=>ae.value?(g(),m(k,{key:0,static:``,title:e.title},{leading:x(()=>[_(r.$slots,`leading`,{},void 0,!0)]),_:3},8,[`title`])):(g(),m(Se,{key:1,open:b.value,"onUpdate:open":o[1]||=e=>b.value=e,side:`bottom`,align:`start`,padding:`menu`,"collision-padding":0},{trigger:x(()=>[i(k,a({title:e.title},r.$attrs),{leading:x(()=>[_(r.$slots,`leading`,{},void 0,!0)]),_:3},16,[`title`])]),default:x(()=>[i(d(se),{ref_key:`listbox`,ref:T,class:`csp-sidebar-switcher`,"model-value":e.selected??void 0,"highlight-on-hover":``},{default:x(()=>[e.filterLabel?(g(),l(u,{key:0},[t(`div`,Ve,[t(`label`,{for:d(S),class:`csp-sidebar-switcher__label`},y(e.filterLabel),9,He),t(`span`,Ue,[i(ie,{name:`ri:search-line`,class:`csp-sidebar-switcher__filter-icon`,"aria-hidden":`true`}),i(d(ce),{id:d(S),modelValue:v.value,"onUpdate:modelValue":o[0]||=e=>v.value=e,type:`search`,autocomplete:`off`,class:`csp-sidebar-switcher__filter-input`,placeholder:e.filterPlaceholder,"auto-focus":``},null,8,[`id`,`modelValue`,`placeholder`])])]),o[2]||=t(`div`,{class:`csp-sidebar-switcher__separator`,"aria-hidden":`true`},null,-1)],64)):s(``,!0),i(d(de),{class:`csp-sidebar-switcher__content`},{default:x(()=>[(g(!0),l(u,null,f(C.value,(e,r)=>(g(),l(u,{key:e.label??r},[r>0?(g(),l(`div`,We)):s(``,!0),i(d(M),null,{default:x(()=>[e.label?(g(),m(d(P),{key:0,class:`csp-sidebar-switcher__label csp-sidebar-switcher__group-label`},{default:x(()=>[n(y(e.label),1)]),_:2},1024)):s(``,!0),(g(!0),l(u,null,f(e.options,e=>(g(),m(d(me),{key:e.value,value:e.value,class:`csp-sidebar-switcher__option`,onSelect:t=>le(e.value)},{default:x(()=>[t(`span`,Ge,[t(`span`,null,y(e.label),1),e.description?(g(),l(`span`,Ke,y(e.description),1)):s(``,!0)]),i(d(I),{class:`csp-sidebar-switcher__option-indicator`},{default:x(()=>[i(ie,{name:`ri:check-line`})]),_:1})]),_:2},1032,[`value`,`onSelect`]))),128))]),_:2},1024)],64))),128))]),_:1}),t(`p`,qe,y(oe.value),1)]),_:1},8,[`model-value`])]),_:3},8,[`open`]))}})})))()}var Ye;function Xe(){return(Xe=e((()=>{Je(),C(),Ye=w(R,[[`__scopeId`,`data-v-6b439f60`]]),R.__docgenInfo=Object.assign({displayName:R.name??R.__name},{exportName:`default`,displayName:`CspSidebarSwitcher`,type:1,props:[{name:`title`,global:!1,description:``,tags:[],required:!0,type:`string`,schema:`string`,declarations:[]},{name:`groups`,global:!1,description:``,tags:[],required:!0,type:`CspSidebarSwitcherGroup[]`,schema:{kind:`array`,type:`CspSidebarSwitcherGroup[]`},declarations:[]},{name:`selected`,global:!1,default:`null`,description:``,tags:[],required:!1,type:`string | null | undefined`,schema:{kind:`enum`,type:`string | null | undefined`,schema:[`undefined`,`null`,`string`]},declarations:[]},{name:`filterLabel`,global:!1,default:`undefined`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`filterPlaceholder`,global:!1,default:`undefined`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`emptyLabel`,global:!1,default:`"Aucun résultat"`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`search`,global:!1,default:`""`,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`key`,global:!0,description:``,tags:[],required:!1,type:`PropertyKey | undefined`,schema:{kind:`enum`,type:`PropertyKey | undefined`,schema:[`undefined`,`string`,`number`,`symbol`]},declarations:[]},{name:`ref`,global:!0,description:``,tags:[],required:!1,type:`VNodeRef | undefined`,schema:{kind:`enum`,type:`VNodeRef | undefined`,schema:[`undefined`,`string`,`Ref<any, any>`,{kind:`event`,type:`(ref: Element | ComponentPublicInstance<{}, {}, {}, {}, {}, {}, {}, {}, false, ComponentOptionsBase<any, any, any, any, any, any, any, any, any, {}, {}, string, {}, {}, {}, string, ComponentProvideOptions>, ... 4 more ..., any> | null, refs: Record<...>): void`}]},declarations:[]},{name:`ref_for`,global:!0,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`ref_key`,global:!0,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`onVue:beforeMount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:mounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:beforeUpdate`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:updated`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:beforeUnmount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:unmounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`class`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]},{name:`style`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]}],events:[{name:`update:search`,description:``,tags:[],type:`[value: string]`,signature:`(event: "update:search", value: string): void`,schema:[`string`],declarations:[]},{name:`select`,description:``,tags:[],type:`[value: string]`,signature:`(event: "select", value: string): void`,schema:[`string`],declarations:[]}],slots:[{name:`leading`,type:`{}`,description:``,tags:[],schema:{kind:`object`,type:`{}`},declarations:[]}],exposed:[],sourceFiles:`/home/runner/work/csplab/csplab/src/web/frontend/src/components/layout/CspSidebar/CspSidebarSwitcher.vue`})})))()}var z;function Ze(){return(Ze=e((()=>{v(),Ce(),ze(),z=o({__name:`CspSidebarTrigger`,setup(e){let{toggle:t,isMobile:n}=Be();return(e,r)=>d(n)?(g(),m(we,{key:0,variant:`tertiary-no-outline`,size:`sm`,icon:`ri:menu-line`,"aria-label":`Ouvrir le menu`,onClick:d(t)},null,8,[`onClick`])):s(``,!0)}})})))()}var Qe;function $e(){return($e=e((()=>{Ze(),Qe=z,z.__docgenInfo=Object.assign({displayName:z.name??z.__name},{exportName:`default`,displayName:`CspSidebarTrigger`,type:1,props:[{name:`key`,global:!0,description:``,tags:[],required:!1,type:`PropertyKey | undefined`,schema:{kind:`enum`,type:`PropertyKey | undefined`,schema:[`undefined`,`string`,`number`,`symbol`]},declarations:[]},{name:`ref`,global:!0,description:``,tags:[],required:!1,type:`VNodeRef | undefined`,schema:{kind:`enum`,type:`VNodeRef | undefined`,schema:[`undefined`,`string`,`Ref<any, any>`,{kind:`event`,type:`(ref: Element | ComponentPublicInstance<{}, {}, {}, {}, {}, {}, {}, {}, false, ComponentOptionsBase<any, any, any, any, any, any, any, any, any, {}, {}, string, {}, {}, {}, string, ComponentProvideOptions>, ... 4 more ..., any> | null, refs: Record<...>): void`}]},declarations:[]},{name:`ref_for`,global:!0,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`ref_key`,global:!0,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`onVue:beforeMount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:mounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:beforeUpdate`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:updated`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:beforeUnmount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:unmounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`class`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]},{name:`style`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]}],events:[],slots:[],exposed:[],sourceFiles:`/home/runner/work/csplab/csplab/src/web/frontend/src/components/layout/CspSidebar/CspSidebarTrigger.vue`})})))()}function B(e,t){return{args:{defaultExpanded:!0,persistState:!1},parameters:{docs:{description:{story:t}}},render:t=>({components:{...U,CspAvatar:oe,CspSidebarSwitcher:Ye,CspPageHeader:Ee},setup(){let n=c(``),r=h(()=>e.groupsFor(n.value)),i=[{label:`Accueil`,to:`/`},{label:`Page`}],a=`${e.title}. Changer d'espace`;return{defaultExpanded:t.defaultExpanded,persistState:t.persistState,switcher:e,ariaLabel:a,search:n,groups:r,breadcrumb:i}},template:`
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
      `})}}var V,H,U,W,G,K,q,J,Y,X,Z,Q,$,et;function tt(){return(tt=e((()=>{v(),b(),ae(),Te(),De(),je(),Fe(),Oe(),Me(),Xe(),$e(),Pe(),V={title:`Compositions/Génériques/CspSidebar`,component:O,parameters:{layout:`fullscreen`,docs:{description:{component:"\nSidebar de navigation adaptée au DSFR.\n\n## Composants\n\n- `CspSidebarProvider` : contexte partagé (état, mobile, raccourcis)\n- `CspSidebar` : panneau de navigation\n- `CspSidebarTrigger` : bouton hamburger mobile (dans le header)\n- `CspSidebarGroup`, `CspSidebarItem`, `CspSidebarLogo`, `CspSidebarUser`\n- `CspSidebarSwitcher` : sélecteur d'espace, avec recherche facultative ; un bloc fixe quand la liste a un seul choix et aucune recherche\n\n## Slots\n\n- `logo` : en-tête, à la hauteur du fil d'Ariane de la page\n- `context` : sous l'en-tête, à la hauteur du titre de la page (sélecteur d'espace ou d'organisme)\n- défaut : entrées de navigation, groupées par `CspSidebarGroup`\n- `footer` : bas de panneau (utilisateur)\n\n## Usage\n\n```vue\n<CspAppShell :navigation=\"navigation\">\n  <!-- contenu de page -->\n</CspAppShell>\n```\n        "}}},argTypes:{defaultExpanded:{control:`boolean`,description:`État initial de la sidebar (ouverte ou fermée)`},persistState:{control:`boolean`,description:`Persister l'état en cookie`}}},H=`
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
`,U={CspSidebar:Ae,CspSidebarGroup:Ne,CspSidebarItem:ke,CspSidebarLogo:Re,CspSidebarProvider:O,CspSidebarTrigger:Qe,CspSidebarUser:Le},W={args:{defaultExpanded:!0,persistState:!1},render:e=>({components:U,setup:()=>({defaultExpanded:e.defaultExpanded,persistState:e.persistState}),template:H})},G={args:{defaultExpanded:!1,persistState:!1},render:e=>({components:U,setup:()=>({defaultExpanded:e.defaultExpanded,persistState:e.persistState}),template:H})},K={args:{defaultExpanded:!0,persistState:!1},parameters:{viewport:{defaultViewport:`mobile1`}},render:e=>({components:U,setup:()=>({defaultExpanded:e.defaultExpanded,persistState:e.persistState}),template:H})},q={name:`Avec liens de navigation`,args:{defaultExpanded:!0,persistState:!1},parameters:{docs:{description:{story:"Navigation simulée : cliquer une entrée change la route (historique mémoire) et met à jour l'état actif en direct. Permet de tester les états actif / inactif sans câbler `is-active` à la main."}}},render:e=>({components:U,setup(){let t=ee();return{defaultExpanded:e.defaultExpanded,persistState:e.persistState,route:t,items:[{icon:`ri:dashboard-line`,label:`Première entrée`,to:`/premiere`},{icon:`ri:briefcase-line`,label:`Deuxième entrée`,to:`/deuxieme`},{icon:`ri:group-line`,label:`Troisième entrée`,to:`/troisieme`},{icon:`ri:settings-3-line`,label:`Quatrième entrée`,to:`/quatrieme`}]}},template:`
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