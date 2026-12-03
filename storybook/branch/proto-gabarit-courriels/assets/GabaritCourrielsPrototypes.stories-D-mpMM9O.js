import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{C as t,Ct as n,D as r,Et as i,G as ee,O as a,S as te,U as o,_ as ne,b as s,gt as c,kt as l,l as u,w as d,x as f}from"./iframe-Pt7vRhef.js";import{n as p,t as m}from"./_plugin-vue_export-helper-BeaddzQ0.js";import{n as h,t as g}from"./CspSwitch-DzZR4qo8.js";import{n as _,t as v}from"./CspSegmentedControl-DEgh4Z1Z.js";var y,b,x,S,C,w,T,E,D,O,k;function A(){return(A=e((()=>{y=`Services du Premier ministre`,b=`Chargé de mission RH`,x=`https://csplab.beta.gouv.fr`,S=`${x}/confidentialite`,C=`notifications@csplab.beta.gouv.fr`,w=`Vous avez reçu une invitation à rejoindre l’organisme **${y}** sur l’ATS CSPLab.`,T=`Vous aurez le rôle d’Agent : vous pourrez accéder à l’espace de l’organisme et participer aux recrutements dont vous ferez partie`,E=[{libelle:`Superviseur`,avant:[w,`Vous aurez le rôle de Superviseur : vous pourrez administrer l’organisme, inviter des utilisateurs, attribuer les responsables des recrutements et gérer toutes les offres d’emploi.`]},{libelle:`Agent`,avant:[w,`${T}.`]},{libelle:`Agent qui rédige`,avant:[w,`${T}, ainsi que rédiger les offres d’emploi.`]},{libelle:`Agent qui rédige et publie`,avant:[w,`${T}, ainsi que rédiger et publier les offres d’emploi.`]}],D={destinataire:`Claude Bernard`,expediteur:`CSPLab`,signature:`L’équipe CSPLab`},O={destinataire:`Camille Martin`,expediteur:`${y} via CSPLab`,signature:`L’équipe ${y}`},k=[{...D,id:`organisme`,libelle:`Invitation organisme`,objet:`Rejoignez l’organisme ${y} sur ATS CSPLab`,apercu:`Activez votre compte pour accéder à votre espace.`,avant:E[0].avant,roles:E,bouton:`Activer mon compte`,lien:`${x}/exemple/organisme`,apres:[`Ce lien est personnel et ne fonctionne qu’une fois. Si vous n’attendiez pas cette invitation, ignorez ce message.`]},{...D,id:`recrutement`,libelle:`Invitation recrutement`,objet:`Suivez le recrutement ${b} sur ATS CSPLab`,apercu:`Accédez au recrutement et à ses candidatures.`,avant:[`Vous avez reçu une invitation à rejoindre l’équipe de recrutement pour l’offre **${b}** au sein de l’organisme ${y}.`,`Vous aurez le rôle de Recruteur : vous pourrez faire avancer les candidatures, communiquer avec les candidats et gérer le processus de recrutement.`],bouton:`Accéder au recrutement`,lien:`${x}/exemple/recrutement`,apres:[`Ce lien est personnel. Si vous n’attendiez pas cette invitation, ignorez ce message.`]},{...O,id:`accuse`,libelle:`Accusé de réception`,objet:`Candidature reçue : ${b}`,apercu:`Suivez son avancement dans votre espace candidat.`,avant:[`Votre candidature à l’offre **${b}** pour l’employeur ${y} a bien été reçue le 12 septembre 2026.`,`Vous pouvez suivre son avancement et échanger avec le recruteur depuis votre espace candidat.`],bouton:`Suivre ma candidature`,lien:`${x}/exemple/candidature`,apres:[]},{...O,id:`message`,libelle:`Nouveau message`,objet:`Nouveau message : ${b}`,apercu:`Connectez-vous à votre espace candidat pour le lire.`,avant:[`Vous avez reçu un nouveau message concernant votre candidature à l’offre **${b}** pour l’employeur ${y}.`],bouton:`Lire le message`,lien:`${x}/exemple/message`,apres:[`Pour répondre, utilisez votre espace candidat.`]},{...D,id:`reponse`,libelle:`Réponse du candidat`,objet:`Réponse de Camille Martin : ${b}`,apercu:`Consultez sa réponse dans la messagerie du recrutement.`,avant:[`Camille Martin a répondu à votre message concernant sa candidature à l’offre **${b}**.`],bouton:`Voir la réponse`,lien:`${x}/exemple/reponse`,apres:[]}]})))()}var j;function M(){return(M=e((()=>{j={organisme:{etiquette:`Invitation`,titre:`Bienvenue dans votre organisme`},recrutement:{etiquette:`Invitation`,titre:`Une équipe de recrutement vous attend`},accuse:{etiquette:`Candidature`,titre:`Votre candidature est bien arrivée`},message:{etiquette:`Message`,titre:`Vous avez reçu un message`},reponse:{etiquette:`Message`,titre:`Vous avez reçu une réponse`}}})))()}function N(e,t,n){return`<circle cx="${e}" cy="${t}" r="14" fill="${n}"/><path d="M${e-6} ${t}l4 4 8-9" fill="none" stroke="${F}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>`}function P(e,t,n,r=1){return`<g transform="translate(${e} ${t}) scale(${r})"><circle cx="0" cy="-14" r="9" fill="${n}"/><path d="M-16 14a16 16 0 0 1 32 0z" fill="${n}"/></g>`}function re(e){let t=`<svg xmlns="http://www.w3.org/2000/svg" width="120" height="96" viewBox="0 0 120 96">${ae[e]}</svg>`;return`data:image/svg+xml,${encodeURIComponent(t)}`}var F,I,L,R,ie,ae;function oe(){return(oe=e((()=>{F=`#000091`,I=`#cacafb`,L=`#ff8d7e`,R=`#6fe4cb`,ie=`#ffd23f`,ae={organisme:`
    <rect x="20" y="22" width="60" height="64" rx="4" fill="${I}"/>
    <path d="M14 26 50 8l36 18z" fill="${F}"/>
    ${[32,50,68].map(e=>[38,54].map(t=>`<rect x="${e-6}" y="${t}" width="12" height="10" rx="2" fill="#fff"/>`).join(``)).join(``)}
    <rect x="42" y="68" width="16" height="18" rx="2" fill="${F}"/>
    ${N(92,74,R)}`,recrutement:`
    <path d="M60 10l4 8 9 1-7 6 2 9-8-5-8 5 2-9-7-6 9-1z" fill="${ie}"/>
    ${P(34,70,L,.9)}
    ${P(86,70,R,.9)}
    ${P(60,74,F,1.15)}`,accuse:`
    <rect x="28" y="10" width="54" height="72" rx="4" fill="#fff" stroke="${F}" stroke-width="3"/>
    ${[26,36,46,56].map((e,t)=>`<rect x="38" y="${e}" width="${t%2?24:34}" height="4" rx="2" fill="${I}"/>`).join(``)}
    ${N(84,74,R)}`,message:`
    <rect x="14" y="34" width="70" height="48" rx="4" fill="${I}"/>
    <path d="M14 38l35 24 35-24" fill="none" stroke="${F}" stroke-width="3" stroke-linejoin="round"/>
    <path d="M70 10h36a6 6 0 0 1 6 6v20a6 6 0 0 1-6 6H86l-10 8v-8h-6a6 6 0 0 1-6-6V16a6 6 0 0 1 6-6z" fill="${L}"/>
    ${[78,88,98].map(e=>`<circle cx="${e}" cy="26" r="3" fill="#fff"/>`).join(``)}`,reponse:`
    <path d="M14 14h52a6 6 0 0 1 6 6v24a6 6 0 0 1-6 6H34l-12 10V50h-8a6 6 0 0 1-6-6V20a6 6 0 0 1 6-6z" fill="${I}"/>
    ${[22,32].map((e,t)=>`<rect x="20" y="${e}" width="${t?28:40}" height="4" rx="2" fill="${F}"/>`).join(``)}
    <path d="M54 42h52a6 6 0 0 1 6 6v22a6 6 0 0 1-6 6h-8v10L86 76H54a6 6 0 0 1-6-6V48a6 6 0 0 1 6-6z" fill="${L}"/>
    ${[62,74,86].map(e=>`<circle cx="${e}" cy="59" r="3" fill="#fff"/>`).join(``)}`}})))()}function se(e,t){return`<img src="${K}" width="${e}" height="${t}" alt="" style="display:block;border:0;">`}function z(e){return e.replaceAll(`&`,`&amp;`).replaceAll(`<`,`&lt;`).replaceAll(`>`,`&gt;`).replaceAll(`"`,`&quot;`)}function ce(e){return e.replace(/\*\*(.+?)\*\*/g,`<strong>$1</strong>`)}function B(e){return e.replaceAll(`**`,``)}function V(e){return e.trim()?`Bonjour ${e.trim()},`:`Bonjour,`}function H(e){return e.map(e=>`<p class="texte" style="margin:0 0 16px;${W}">${ce(z(e))}</p>`).join(`
`)}function le(){return`<tr><td style="font-size:0;line-height:0;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td width="60%" height="6" bgcolor="#000091" style="font-size:0;line-height:0;">&nbsp;</td>
<td width="25%" height="6" bgcolor="#ff8d7e" style="font-size:0;line-height:0;">&nbsp;</td>
<td width="15%" height="6" bgcolor="#6fe4cb" style="font-size:0;line-height:0;">&nbsp;</td>
</tr></table></td></tr>`}function ue(e){let{etiquette:t,titre:n}=j[e.id];return`<tr><td class="marge" style="padding:16px 16px 0;">
<table role="presentation" class="heros" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#ececfe" style="border-radius:8px;">
<tr>
<td class="heros-texte" valign="middle" style="padding:20px 8px 20px 24px;">
<p style="margin:0 0 8px;"><span class="etiquette" style="display:inline-block;padding:2px 8px;border-radius:4px;background-color:#000091;${U}font-size:12px;line-height:20px;font-weight:bold;text-transform:uppercase;letter-spacing:1px;color:#ffffff;">${z(t)}</span></p>
<h1 class="titre" style="margin:0;${U}font-size:22px;line-height:28px;font-weight:bold;color:#000091;">${z(n)}</h1>
</td>
<td class="heros-image" width="120" valign="bottom" align="right" style="padding:12px 16px 12px 0;">
<img class="illu" src="${re(e.id)}" width="120" height="96" alt="" style="display:block;border:0;">
</td>
</tr>
</table>
</td></tr>`}function de(e,t,n,r=!1){let i=z(e.lien);return`<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="supported-color-schemes" content="light dark">
<title>${z(e.objet)}</title>
<style>
:root { color-scheme: light dark; }
@media (max-width: 620px) {
  .fond { padding: 0 !important; }
  .marge { padding-left: 20px !important; padding-right: 20px !important; }
}
@media (prefers-color-scheme: dark) {
  .fond, .fond-page { background-color: #161616 !important; }
  .carte { background-color: #1e1e1e !important; }
  .texte { color: #ffffff !important; }
  .mention { color: #cecece !important; }
  .lien { color: #8585f6 !important; }
  .bouton { background-color: #8585f6 !important; }
  .bouton a { color: #000091 !important; }
  .trait { border-color: #666666 !important; }
}${r?pe:``}
</style>
</head>
<body class="fond-page" bgcolor="#f6f6f6" style="margin:0;padding:0;background-color:#f6f6f6;">
<div style="display:none;max-height:0;overflow:hidden;mso-hide:all;">${z(e.apercu)}${`&#847;&zwnj;&nbsp;`.repeat(60)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
<tr><td class="fond" align="center" bgcolor="#f6f6f6" style="padding:24px 0;">
<!--[if mso]><table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->
<table role="presentation" class="carte" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#ffffff" style="max-width:600px;">
${r?le():``}<tr><td class="marge trait" align="left" style="padding:16px 32px;${r?``:`border-bottom:1px solid #dddddd;`}">
${t}
</td></tr>
${r?ue(e):``}<tr><td class="marge" align="left" style="padding:24px 32px 8px;">
<p class="texte" style="margin:0 0 16px;${W}">${z(V(n))}</p>
${H(e.avant)}
<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:8px 0 16px;">
<tr><td class="bouton" align="center" bgcolor="#000091" style="mso-padding-alt:12px 24px;${r?`border-radius:8px;`:``}">
<a href="${i}" style="display:inline-block;padding:12px 24px;${r?`border-radius:8px;`:``}${U}font-size:16px;line-height:24px;font-weight:bold;color:#ffffff;text-decoration:none;">${z(e.bouton)}</a>
</td></tr>
</table>
<p class="mention" style="margin:0 0 24px;${U}font-size:14px;line-height:21px;color:#3a3a3a;">Si le bouton ne fonctionne pas, copiez ce lien dans votre navigateur :<br>
<a class="lien" href="${i}" style="color:#000091;word-break:break-all;">${i}</a></p>
${H(e.apres)}
<p class="texte" style="margin:0 0 16px;${W}">${z(e.signature)}</p>
</td></tr>
<tr><td class="marge trait${r?` pied`:``}" align="left" ${r?`bgcolor="#f6f6f6" `:``}style="padding:16px 32px 24px;border-top:1px solid #dddddd;">
<p class="mention" style="margin:0 0 8px;${U}font-size:14px;line-height:21px;color:#3a3a3a;">${G}</p>
<p style="margin:0;${U}font-size:14px;line-height:21px;"><a class="lien" href="${S}" style="color:#000091;">Données personnelles</a></p>
</td></tr>
</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr>
</table>
</body>
</html>`}function fe(e,t,n=!1){return[`République Française - CSPLab`,...n?[j[e.id].titre.toUpperCase()]:[],V(t),...e.avant.map(B),`${e.bouton} :\n${e.lien}`,...e.apres.map(B),e.signature,`---`,G,`Données personnelles : ${S}`].join(`

`)}var U,W,G,K,pe;function q(){return(q=e((()=>{A(),M(),oe(),U=`font-family:Marianne,Arial,sans-serif;`,W=`${U}font-size:16px;line-height:24px;color:#161616;`,G=`Ce courriel a été envoyé automatiquement par CSPLab. Les réponses ne sont pas transmises : utilisez le lien ci-dessus.`,K=`data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20width%3D%2282%22%20height%3D%2230%22%3E%3Crect%20x%3D%221%22%20y%3D%221%22%20width%3D%2280%22%20height%3D%2228%22%20fill%3D%22%23eee%22%20stroke%3D%22%23777%22%20stroke-dasharray%3D%224%203%22%2F%3E%3C%2Fsvg%3E`,pe=`
.carte { border-radius: 12px; overflow: hidden; }
@media (max-width: 620px) {
  .carte { border-radius: 0; }
  .illu { width: 80px !important; height: 64px !important; }
  .heros-image { width: 80px !important; padding-right: 8px !important; }
  .heros-texte { padding-left: 16px !important; }
  .titre { font-size: 20px !important; line-height: 26px !important; }
}
@media (prefers-color-scheme: dark) {
  .heros { background-color: #26264a !important; }
  .titre { color: #ffffff !important; }
  .etiquette { background-color: #cacafb !important; color: #000091 !important; }
  .pied { background-color: #2a2a2a !important; }
}`})))()}var me,he,ge,_e,ve,ye,be,J;function xe(){return(xe=e((()=>{u(),_(),h(),A(),q(),me={class:`apercu`},he={class:`apercu__reglages`},ge={class:`apercu__boite`},_e={key:0,class:`apercu__texte`},ve={key:1,class:`apercu__cadres`},ye={class:`apercu__titre`},be=[`title`,`srcdoc`],J=a({__name:`ApercuCourriel`,props:{entetes:{}},setup(e){let a=e,u=c(`organisme`),p=c(`ordinateur`),m=c(!1),h=c(!1),_=c(!1),y=c(!1),b=c(0),x=c(!1),S=k.map(e=>({value:e.id,label:e.libelle})),w=[{value:`ordinateur`,label:`Ordinateur`},{value:`telephone`,label:`Téléphone`}],T=s(()=>k.find(e=>e.id===u.value)),E=s(()=>T.value.roles?.map((e,t)=>({value:String(t),label:e.libelle}))??[]),D=s({get:()=>String(b.value),set:e=>{b.value=Number(e)}}),O=s(()=>{let e=T.value.roles?.[b.value];return e?{...T.value,avant:e.avant}:T.value}),A=s(()=>y.value?``:O.value.destinataire),j=s(()=>fe(O.value,A.value,x.value)),M=s(()=>a.entetes.map(({titre:e,html:t})=>{let n=de(O.value,t,A.value,x.value);return n=n.replaceAll(`@media (prefers-color-scheme: dark)`,m.value?`@media all`:`@media not all`),h.value&&(n=n.replace(/(<img[^>]*?) src="[^"]*"/g,`$1`)),{titre:e,source:n}}));return(e,a)=>(o(),d(`div`,me,[f(`div`,he,[r(v,{modelValue:u.value,"onUpdate:modelValue":a[0]||=e=>u.value=e,legend:`Courriel`,size:`sm`,options:n(S)},null,8,[`modelValue`,`options`]),E.value.length?(o(),te(v,{key:0,modelValue:D.value,"onUpdate:modelValue":a[1]||=e=>D.value=e,legend:`Rôle`,size:`sm`,options:E.value},null,8,[`modelValue`,`options`])):t(``,!0),r(v,{modelValue:p.value,"onUpdate:modelValue":a[2]||=e=>p.value=e,legend:`Écran`,size:`sm`,options:w},null,8,[`modelValue`]),r(g,{modelValue:x.value,"onUpdate:modelValue":a[3]||=e=>x.value=e,label:`Mode design`},null,8,[`modelValue`]),r(g,{modelValue:m.value,"onUpdate:modelValue":a[4]||=e=>m.value=e,label:`Mode sombre`},null,8,[`modelValue`]),r(g,{modelValue:h.value,"onUpdate:modelValue":a[5]||=e=>h.value=e,label:`Images désactivées`},null,8,[`modelValue`]),r(g,{modelValue:_.value,"onUpdate:modelValue":a[6]||=e=>_.value=e,label:`Texte brut`},null,8,[`modelValue`]),r(g,{modelValue:y.value,"onUpdate:modelValue":a[7]||=e=>y.value=e,label:`Nom manquant`},null,8,[`modelValue`])]),f(`dl`,ge,[a[8]||=f(`dt`,null,`De`,-1),f(`dd`,null,l(O.value.expediteur)+` <`+l(n(C))+`>`,1),a[9]||=f(`dt`,null,`Objet`,-1),f(`dd`,null,[f(`strong`,null,l(O.value.objet),1)]),a[10]||=f(`dt`,null,`Aperçu`,-1),f(`dd`,null,l(O.value.apercu),1)]),_.value?(o(),d(`pre`,_e,l(j.value),1)):(o(),d(`div`,ve,[(o(!0),d(ne,null,ee(M.value,e=>(o(),d(`section`,{key:e.titre},[f(`h2`,ye,l(e.titre),1),f(`iframe`,{class:i([`apercu__cadre`,`apercu__cadre--${p.value}`]),title:`Courriel, variante ${e.titre}`,srcdoc:e.source,sandbox:`allow-same-origin`},null,10,be)]))),128))]))]))}})})))()}var Se;function Y(){return(Y=e((()=>{xe(),p(),Se=m(J,[[`__scopeId`,`data-v-e1c9d9fd`]]),J.__docgenInfo=Object.assign({displayName:J.name??J.__name},{exportName:`default`,displayName:`ApercuCourriel`,type:1,props:[{name:`entetes`,global:!1,description:``,tags:[],required:!0,type:`{ titre: string; html: string; }[]`,schema:{kind:`array`,type:`{ titre: string; html: string; }[]`},declarations:[]},{name:`key`,global:!0,description:``,tags:[],required:!1,type:`PropertyKey | undefined`,schema:{kind:`enum`,type:`PropertyKey | undefined`,schema:[`undefined`,`string`,`number`,`symbol`]},declarations:[]},{name:`ref`,global:!0,description:``,tags:[],required:!1,type:`VNodeRef | undefined`,schema:{kind:`enum`,type:`VNodeRef | undefined`,schema:[`undefined`,`string`,`Ref<any, any>`,{kind:`event`,type:`(ref: Element | ComponentPublicInstance<{}, {}, {}, {}, {}, {}, {}, {}, false, ComponentOptionsBase<any, any, any, any, any, any, any, any, any, {}, {}, string, {}, {}, {}, string, ComponentProvideOptions>, ... 4 more ..., any> | null, refs: Record<...>): void`}]},declarations:[]},{name:`ref_for`,global:!0,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`ref_key`,global:!0,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`onVue:beforeMount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:mounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:beforeUpdate`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:updated`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:beforeUnmount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:unmounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`class`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]},{name:`style`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]}],events:[],slots:[],exposed:[],sourceFiles:`/home/runner/work/csplab/csplab/src/web/frontend/src/stories/prototypes/gabarit-courriels/shared/ApercuCourriel.vue`})})))()}var X,Ce;function we(){return(we=e((()=>{q(),X=`font-family:Marianne,Arial,sans-serif;`,Ce=`<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
<tr>
<td width="41" valign="middle" style="padding-right:8px;">${se(41,15)}</td>
<td valign="middle">
<p class="texte" style="margin:0;${X}font-size:12px;line-height:16px;font-weight:bold;text-transform:uppercase;color:#161616;">République Française</p>
</td>
<td align="right" valign="middle">
<p class="texte" style="margin:0;${X}font-size:16px;line-height:24px;font-weight:bold;color:#161616;">CSPLab</p>
</td>
</tr>
</table>`})))()}var Z;function Te(){return(Te=e((()=>{u(),Y(),we(),Z=a({__name:`Compacte`,setup(e){return(e,t)=>(o(),te(Se,{entetes:[{titre:`Compacte`,html:n(Ce)}]},null,8,[`entetes`]))}})})))()}var Ee;function De(){return(De=e((()=>{Te(),Ee=Z,Z.__docgenInfo=Object.assign({displayName:Z.name??Z.__name},{exportName:`default`,displayName:`Compacte`,type:1,props:[{name:`key`,global:!0,description:``,tags:[],required:!1,type:`PropertyKey | undefined`,schema:{kind:`enum`,type:`PropertyKey | undefined`,schema:[`undefined`,`string`,`number`,`symbol`]},declarations:[]},{name:`ref`,global:!0,description:``,tags:[],required:!1,type:`VNodeRef | undefined`,schema:{kind:`enum`,type:`VNodeRef | undefined`,schema:[`undefined`,`string`,`Ref<any, any>`,{kind:`event`,type:`(ref: Element | ComponentPublicInstance<{}, {}, {}, {}, {}, {}, {}, {}, false, ComponentOptionsBase<any, any, any, any, any, any, any, any, any, {}, {}, string, {}, {}, {}, string, ComponentProvideOptions>, ... 4 more ..., any> | null, refs: Record<...>): void`}]},declarations:[]},{name:`ref_for`,global:!0,description:``,tags:[],required:!1,type:`boolean | undefined`,schema:{kind:`enum`,type:`boolean | undefined`,schema:[`undefined`,`false`,`true`]},declarations:[]},{name:`ref_key`,global:!0,description:``,tags:[],required:!1,type:`string | undefined`,schema:{kind:`enum`,type:`string | undefined`,schema:[`undefined`,`string`]},declarations:[]},{name:`onVue:beforeMount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:mounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:beforeUpdate`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:updated`,global:!0,description:``,tags:[],required:!1,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:{kind:`enum`,type:`VNodeUpdateHook | VNodeUpdateHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>, oldVNode: VNode<RendererNode, RendererElement, { ...; }>): void`},{kind:`array`,type:`VNodeUpdateHook[]`}]},declarations:[]},{name:`onVue:beforeUnmount`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`onVue:unmounted`,global:!0,description:``,tags:[],required:!1,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:{kind:`enum`,type:`VNodeMountHook | VNodeMountHook[] | undefined`,schema:[`undefined`,{kind:`event`,type:`(vnode: VNode<RendererNode, RendererElement, { [key: string]: any; }>): void`},{kind:`array`,type:`VNodeMountHook[]`}]},declarations:[]},{name:`class`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]},{name:`style`,global:!0,description:``,tags:[],required:!1,type:`unknown`,schema:`unknown`,declarations:[]}],events:[],slots:[],exposed:[],sourceFiles:`/home/runner/work/csplab/csplab/src/web/frontend/src/stories/prototypes/gabarit-courriels/variants/compacte/Compacte.vue`})})))()}var Oe,Q,ke;function $(){return($=e((()=>{De(),Oe={title:`Prototypes/Gabarit courriels`,parameters:{layout:`fullscreen`}},Q={name:`B. Compacte`,render:()=>({components:{Compacte:Ee},template:`<Compacte />`})},ke=[`VarianteB`],Q.parameters={...Q.parameters,docs:{...Q.parameters?.docs,source:{originalSource:`{
  name: 'B. Compacte',
  render: () => ({
    components: {
      Compacte
    },
    template: '<Compacte />'
  })
}`,...Q.parameters?.docs?.source}}}})))()}$();export{Q as VarianteB,ke as __namedExportsOrder,Oe as default};