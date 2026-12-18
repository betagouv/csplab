import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{Mt as t,O as n,m as r,mt as i,nt as a}from"./iframe-BGij-xHU.js";import{a as o,i as s,n as c,o as l,r as u,t as d}from"./AtsApp-CyC34Rsa.js";import{At as f,Pt as p,X as m,Y as h,ct as g,d as _,dn as v,f as y,ft as b,it as x,mn as S,mt as C,nt as w,rt as T,wt as E,zt as D}from"./NavEtapes-B18won2B.js";function O(e){p.organisme.validationActive=!0;let t=p.offres.find(t=>t.id===e);if(!t)throw Error(`Missing demo offer ${e}`);return t}var k,A,j,M,N,P;function F(){return(F=e((()=>{r(),C(),c(),s(),S(),y(),x(),l(),D(),k=`Paul Martin`,A={title:`Prototypes/Offre (avec autorisation)/Compositions`,id:`prototypes-offre-autorisation-compositions`,parameters:{layout:`padded`,docs:{description:{component:`Pistes d'exploration UX du circuit d'autorisation exposées isolément pour arbitrage : entrée et file de traitement côté valideur, poste de décision avec références du poste intégrées, et lisibilité des champs verrouillés côté rédacteur.`}}}},j={name:`1. Entrée côté valideur (navigation et file)`,parameters:{layout:`fullscreen`},args:{validatorEntry:`sidebar`},argTypes:{validatorEntry:{name:`Entrée des demandes à autoriser`,control:{type:`inline-radio`,labels:{sidebar:`Vue dédiée « Autorisations » (barre latérale)`,tab:`Onglet « À autoriser » dans Offres d'emploi`,filter:`Filtre « À autoriser par moi » dans En préparation`}},options:[`sidebar`,`tab`,`filter`]}},render:e=>({components:{AtsApp:d},setup(){return{args:e,depart:n(()=>e.validatorEntry===`sidebar`?{nom:`autorisations`}:{nom:`offres`}),VALIDEUR:k}},template:`
      <AtsApp
        :key="args.validatorEntry"
        :depart="depart"
        :connecte="VALIDEUR"
        :validator-entry="args.validatorEntry"
        validator-workspace="integrated"
        authorization-mark="lock-only"
      />
    `})},M={name:`2. Poste de décision du valideur (champs examinés, références, 3 décisions)`,args:{validatorWorkspace:`integrated`},argTypes:{validatorWorkspace:{name:`Saisie des 3 références réservées au valideur`,control:{type:`inline-radio`,labels:{integrated:`Sur place dans l'onglet Autorisation (sans quitter l'écran)`,linked:`Lien « Les remplir » vers l'onglet Annonce`}},options:[`integrated`,`linked`]}},render:e=>({components:{OngletAutorisation:o},setup(){f.nom=k;let n=O(`OFF-2026-0160`),r=t(e.validatorWorkspace);return i(()=>e.validatorWorkspace,e=>{r.value=e}),a(T,t(!0)),a(h,t(`lock-only`)),a(w,r),a(m,{ecran:t({nom:`offre`,id:n.id,section:`autorisation`}),aller:()=>{},notifier:()=>{},flash:t(null)}),{args:e,offer:n}},template:`
      <div style="max-width: 72rem; margin: 0 auto; padding: 0 1rem 2rem; background: var(--background-default-grey);">
        <OngletAutorisation :offre="offer" />
      </div>
    `})},N={name:`3. Champs verrouillés et annonce modifiable côté rédacteur`,args:{mode:`lock-only`,etatOffre:`validee`},argTypes:{mode:{name:`Signalement des champs soumis à autorisation`,control:{type:`inline-radio`,labels:{"lock-only":`Sobre : bandeau unique + cadenas discret (zéro pastille répétée)`,grouped:`Champs regroupés dans l'étape « Le recrutement à autoriser »`,mention:`Mention « Verrouillé » sur chaque champ`}},options:[`lock-only`,`grouped`,`mention`]},etatOffre:{name:`État de l'offre`,control:{type:`inline-radio`,labels:{validee:`Autorisée (champs autorisés verrouillés, annonce modifiable)`,en_attente:`En attente d'autorisation (champs demandés verrouillés)`}},options:[`validee`,`en_attente`]}},render:e=>({components:{BandeauAutorisation:u,FormAnnonce:_},setup(){f.nom=E;let r=n(()=>O(e.etatOffre===`validee`?`OFF-2026-0159`:`OFF-2026-0148`)),o=n(()=>e.mode===`grouped`?`en_tete`:`sur_place`),s=n(()=>e.mode===`mention`?`mention`:`lock-only`);i(o,e=>v(e),{immediate:!0});let c=n(()=>e.mode===`grouped`?`demande`:`poste`);return a(T,t(!0)),a(h,s),a(g,n(()=>b(r.value))),a(m,{ecran:t({nom:`rediger`,id:r.value.id}),aller:()=>{},notifier:()=>{},flash:t(null)}),{args:e,offer:r,partie:c}},template:`
      <div style="max-width: 52rem; display: flex; flex-direction: column; gap: 1.5rem; padding: 1.5rem 2rem; background: var(--background-default-grey);">
        <BandeauAutorisation :offre="offer" />
        <FormAnnonce :key="partie + '-' + args.etatOffre" :offre="offer" :partie="partie" />
      </div>
    `})},P=[`EntreeValideur`,`PosteDecisionValideur`,`SocleVerrouilleRedacteur`],j.parameters={...j.parameters,docs:{...j.parameters?.docs,source:{originalSource:`{
  name: '1. Entrée côté valideur (navigation et file)',
  parameters: {
    layout: 'fullscreen'
  },
  args: {
    validatorEntry: 'sidebar'
  },
  argTypes: {
    validatorEntry: {
      name: 'Entrée des demandes à autoriser',
      control: {
        type: 'inline-radio',
        labels: {
          sidebar: 'Vue dédiée « Autorisations » (barre latérale)',
          tab: 'Onglet « À autoriser » dans Offres d\\'emploi',
          filter: 'Filtre « À autoriser par moi » dans En préparation'
        }
      },
      options: ['sidebar', 'tab', 'filter'] satisfies ValidatorEntry[]
    }
  },
  render: args => ({
    components: {
      AtsApp
    },
    setup() {
      const depart = computed<Ecran>(() => args.validatorEntry === 'sidebar' ? {
        nom: 'autorisations'
      } : {
        nom: 'offres'
      });
      return {
        args,
        depart,
        VALIDEUR
      };
    },
    template: \`
      <AtsApp
        :key="args.validatorEntry"
        :depart="depart"
        :connecte="VALIDEUR"
        :validator-entry="args.validatorEntry"
        validator-workspace="integrated"
        authorization-mark="lock-only"
      />
    \`
  })
}`,...j.parameters?.docs?.source}}},M.parameters={...M.parameters,docs:{...M.parameters?.docs,source:{originalSource:`{
  name: '2. Poste de décision du valideur (champs examinés, références, 3 décisions)',
  args: {
    validatorWorkspace: 'integrated'
  },
  argTypes: {
    validatorWorkspace: {
      name: 'Saisie des 3 références réservées au valideur',
      control: {
        type: 'inline-radio',
        labels: {
          integrated: 'Sur place dans l\\'onglet Autorisation (sans quitter l\\'écran)',
          linked: 'Lien « Les remplir » vers l\\'onglet Annonce'
        }
      },
      options: ['integrated', 'linked'] satisfies ValidatorWorkspace[]
    }
  },
  render: args => ({
    components: {
      OngletAutorisation
    },
    setup() {
      compte.nom = VALIDEUR;
      const offer = findOffer('OFF-2026-0160');
      const workspace = ref<ValidatorWorkspace>(args.validatorWorkspace);
      watch(() => args.validatorWorkspace, val => {
        workspace.value = val;
      });
      provide(WITH_AUTHORIZATION, ref(true));
      provide(AUTHORIZATION_MARK, ref<AuthorizationMark>('lock-only'));
      provide(VALIDATOR_WORKSPACE, workspace);
      provide(NAV, {
        ecran: ref<Ecran>({
          nom: 'offre',
          id: offer.id,
          section: 'autorisation'
        }),
        aller: () => {},
        notifier: () => {},
        flash: ref(null)
      });
      return {
        args,
        offer
      };
    },
    template: \`
      <div style="max-width: 72rem; margin: 0 auto; padding: 0 1rem 2rem; background: var(--background-default-grey);">
        <OngletAutorisation :offre="offer" />
      </div>
    \`
  })
}`,...M.parameters?.docs?.source}}},N.parameters={...N.parameters,docs:{...N.parameters?.docs,source:{originalSource:`{
  name: '3. Champs verrouillés et annonce modifiable côté rédacteur',
  args: {
    mode: 'lock-only',
    etatOffre: 'validee'
  },
  argTypes: {
    mode: {
      name: 'Signalement des champs soumis à autorisation',
      control: {
        type: 'inline-radio',
        labels: {
          'lock-only': 'Sobre : bandeau unique + cadenas discret (zéro pastille répétée)',
          'grouped': 'Champs regroupés dans l\\'étape « Le recrutement à autoriser »',
          'mention': 'Mention « Verrouillé » sur chaque champ'
        }
      },
      options: ['lock-only', 'grouped', 'mention'] satisfies SocleVisualMode[]
    },
    etatOffre: {
      name: 'État de l\\'offre',
      control: {
        type: 'inline-radio',
        labels: {
          validee: 'Autorisée (champs autorisés verrouillés, annonce modifiable)',
          en_attente: 'En attente d\\'autorisation (champs demandés verrouillés)'
        }
      },
      options: ['validee', 'en_attente'] satisfies OfferLockState[]
    }
  },
  render: args => ({
    components: {
      BandeauAutorisation,
      FormAnnonce
    },
    setup() {
      compte.nom = UTILISATEUR;
      const offer = computed(() => findOffer(args.etatOffre === 'validee' ? 'OFF-2026-0159' : 'OFF-2026-0148'));
      const placement = computed<PlacementSocle>(() => args.mode === 'grouped' ? 'en_tete' : 'sur_place');
      const mark = computed<AuthorizationMark>(() => args.mode === 'mention' ? 'mention' : 'lock-only');
      watch(placement, p => choisirPlacement(p), {
        immediate: true
      });
      const partie = computed(() => args.mode === 'grouped' ? 'demande' : 'poste');
      provide(WITH_AUTHORIZATION, ref(true));
      provide(AUTHORIZATION_MARK, mark);
      provide(CLE_VERROUS, computed(() => champsVerrouilles(offer.value)));
      provide(NAV, {
        ecran: ref<Ecran>({
          nom: 'rediger',
          id: offer.value.id
        }),
        aller: () => {},
        notifier: () => {},
        flash: ref(null)
      });
      return {
        args,
        offer,
        partie
      };
    },
    template: \`
      <div style="max-width: 52rem; display: flex; flex-direction: column; gap: 1.5rem; padding: 1.5rem 2rem; background: var(--background-default-grey);">
        <BandeauAutorisation :offre="offer" />
        <FormAnnonce :key="partie + '-' + args.etatOffre" :offre="offer" :partie="partie" />
      </div>
    \`
  })
}`,...N.parameters?.docs?.source}}}})))()}F();export{j as EntreeValideur,M as PosteDecisionValideur,N as SocleVerrouilleRedacteur,P as __namedExportsOrder,A as default};