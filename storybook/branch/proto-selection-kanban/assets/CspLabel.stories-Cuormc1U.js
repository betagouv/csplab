import{n as e}from"./rolldown-runtime-sJBDdmOt.js";import{r as t,t as n}from"./palette-Cg_tbB0u.js";import{n as r,t as i}from"./CspLabel-BrVwP0rK.js";var a,o,s,c,l;function u(){return(u=e((()=>{r(),t(),a={title:`Éléments/Génériques/CspLabel`,component:i,tags:[`autodocs`],parameters:{controls:{include:[`label`,`color`,`size`,`bordered`,`outlined`,`dot`,`clickable`,`dismissLabel`]},docs:{description:{component:`Étiquette de catégorie : fond teinté, texte et pastille d'une couleur de la palette. Le libellé porte l'information, la couleur aide au repérage.`}}},argTypes:{label:{control:{type:`text`},description:`Libellé de l'étiquette.`,table:{type:{summary:`string`}}},color:{control:{type:`select`},options:[...n],description:`Couleur de la palette.`,table:{type:{summary:`PaletteColor`},defaultValue:{summary:`grey`}}},size:{control:{type:`radio`},options:[`sm`,`md`],description:`Taille de l'étiquette.`,table:{type:{summary:`sm | md`},defaultValue:{summary:`sm`}}},bordered:{control:{type:`boolean`},description:`Filet de 1 px, de la couleur de la pastille à 26 % d'opacité.`,table:{type:{summary:`boolean`},defaultValue:{summary:`true`}}},outlined:{control:{type:`boolean`},description:`Fond transparent et filet gris, sans la couleur de la palette.`,table:{type:{summary:`boolean`},defaultValue:{summary:`false`}}},dot:{control:{type:`boolean`},description:`Pastille de couleur devant le libellé.`,table:{type:{summary:`boolean`},defaultValue:{summary:`true`}}},clickable:{control:{type:`boolean`},description:"Affiche l'étiquette comme un bouton, avec ses états de survol, d'appui et de focus. Quand le libellé seul ne décrit pas l'action, on donne le nom accessible par `aria-label`.",table:{type:{summary:`boolean`},defaultValue:{summary:`false`}}},dismissLabel:{control:{type:`text`},description:"Ajoute une croix après le libellé, qui émet `dismiss`. La valeur est le nom accessible de la croix.",table:{type:{summary:`string`}}}},args:{label:`Libellé`,color:`blue`,size:`sm`,bordered:!0,outlined:!1,dot:!0,clickable:!1}},o={name:`Par défaut`},s={name:`Couleurs, avec et sans filet`,render:()=>({components:{CspLabel:i},setup(){return{colors:n,sizes:[`sm`,`md`]}},template:`
      <div class="flex flex-col gap-4">
        <template v-for="size in sizes" :key="size">
          <div v-for="bordered in [true, false]" :key="String(bordered)" class="flex flex-row gap-2 flex-wrap">
            <CspLabel v-for="color in colors" :key="color" :label="color" :color="color" :size="size" :bordered="bordered" />
          </div>
        </template>
      </div>
    `}),parameters:{controls:{disable:!0}}},c={name:`Avec une croix`,args:{clickable:!0,dismissLabel:`Retirer Libellé`}},l=[`Default`,`Palette`,`Dismissible`],o.parameters={...o.parameters,docs:{...o.parameters?.docs,source:{originalSource:`{
  name: 'Par défaut'
}`,...o.parameters?.docs?.source}}},s.parameters={...s.parameters,docs:{...s.parameters?.docs,source:{originalSource:`{
  name: 'Couleurs, avec et sans filet',
  render: () => ({
    components: {
      CspLabel
    },
    setup() {
      return {
        colors: PALETTE_COLORS,
        sizes: ['sm', 'md']
      };
    },
    template: \`
      <div class="flex flex-col gap-4">
        <template v-for="size in sizes" :key="size">
          <div v-for="bordered in [true, false]" :key="String(bordered)" class="flex flex-row gap-2 flex-wrap">
            <CspLabel v-for="color in colors" :key="color" :label="color" :color="color" :size="size" :bordered="bordered" />
          </div>
        </template>
      </div>
    \`
  }),
  parameters: {
    controls: {
      disable: true
    }
  }
}`,...s.parameters?.docs?.source}}},c.parameters={...c.parameters,docs:{...c.parameters?.docs,source:{originalSource:`{
  name: 'Avec une croix',
  args: {
    clickable: true,
    dismissLabel: 'Retirer Libellé'
  }
}`,...c.parameters?.docs?.source}}}})))()}u();export{o as Default,c as Dismissible,s as Palette,l as __namedExportsOrder,a as default};