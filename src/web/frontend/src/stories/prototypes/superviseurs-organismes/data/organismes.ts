// Organismes fictifs du tableau « Gestion des organismes » : une ligne par état demandé par Alice (01/12/2026), dans
// l'ordre de sa liste. Seule la colonne « Superviseurs » change de forme : une liste au lieu d'un texte.

/** Une personne dans une cellule : compte créé (prénom, nom) ou invitation en attente (courriel seul). */
export type Personne
  = | { compte: true, prenom: string, nom: string }
    | { compte: false, email: string }

export type Superviseur = Personne

/** Les noms du proto « offres » sont des textes : un texte avec « @ » est une invitation en attente. */
export function personneDe(texte: string): Personne {
  if (texte.includes('@')) {
    return { compte: false, email: texte }
  }
  const [prenom = '', ...nom] = texte.split(' ')
  return { compte: true, prenom, nom: nom.join(' ') }
}

export interface Organisme {
  uuid: string
  nom: string
  siret: string
  superviseurs: Superviseur[]
  gestionAts: boolean
  derniereActivite: string
  nombreAgents: number
  nombreRecrutements: number
}

function ilYa(jours: number): string {
  const d = new Date()
  d.setHours(12, 0, 0, 0)
  d.setDate(d.getDate() - jours)
  return d.toISOString()
}

const compte = (prenom: string, nom: string): Superviseur => ({ compte: true, prenom, nom })
const invite = (email: string): Superviseur => ({ compte: false, email })

export const ORGANISMES: Organisme[] = [
  // 1. Un seul superviseur avec un compte créé
  { uuid: 'o1', nom: 'Commune de Briançon', siret: '21050023200016', superviseurs: [compte('Antoine', 'Fichet')], gestionAts: true, derniereActivite: ilYa(1), nombreAgents: 12, nombreRecrutements: 4 },
  // 2. Un seul superviseur invité, sans compte créé
  { uuid: 'o2', nom: 'DREAL Occitanie', siret: '13001860100015', superviseurs: [invite('marie.dupont@exemple.fr')], gestionAts: false, derniereActivite: ilYa(9), nombreAgents: 0, nombreRecrutements: 0 },
  // 3. Deux superviseurs avec des comptes créés
  { uuid: 'o3', nom: 'Ministère de la Transition écologique', siret: '11000201100044', superviseurs: [compte('Antoine', 'Fichet'), compte('Sophie', 'Martin')], gestionAts: true, derniereActivite: ilYa(0), nombreAgents: 48, nombreRecrutements: 17 },
  // 4. Deux superviseurs dont un avec un compte créé et un invité en attente
  { uuid: 'o4', nom: 'Préfecture du Rhône', siret: '17690001800014', superviseurs: [compte('Karim', 'Benali'), invite('lea.girard@rhone.gouv.fr')], gestionAts: true, derniereActivite: ilYa(3), nombreAgents: 21, nombreRecrutements: 6 },
  // 5. Trois superviseurs avec des comptes créés
  { uuid: 'o5', nom: 'Centre hospitalier de Gap', siret: '26050007500019', superviseurs: [compte('Julie', 'Mercier'), compte('Thomas', 'Lambert'), compte('Inès', 'Garnier')], gestionAts: true, derniereActivite: ilYa(2), nombreAgents: 35, nombreRecrutements: 11 },
  // 6. Trois superviseurs dont un invité en attente
  { uuid: 'o6', nom: 'Département des Hautes-Alpes', siret: '22050001100016', superviseurs: [compte('Antoine', 'Fichet'), invite('marie.dupont@exemple.fr'), compte('Romain', 'Faure')], gestionAts: true, derniereActivite: ilYa(5), nombreAgents: 26, nombreRecrutements: 8 },
  // 7. Quatre superviseurs avec plusieurs comptes créés et invitations en attente
  { uuid: 'o7', nom: 'Région Sud', siret: '23130002100012', superviseurs: [invite('paul.roux@maregionsud.fr'), compte('Clara', 'Rousseau'), invite('n.henry@maregionsud.fr'), compte('Hugo', 'Bonnet')], gestionAts: true, derniereActivite: ilYa(1), nombreAgents: 62, nombreRecrutements: 23 },
  // 8. Aucun superviseur
  { uuid: 'o8', nom: 'Communauté de communes du Briançonnais', siret: '24050036900011', superviseurs: [], gestionAts: false, derniereActivite: ilYa(41), nombreAgents: 0, nombreRecrutements: 0 },
]
