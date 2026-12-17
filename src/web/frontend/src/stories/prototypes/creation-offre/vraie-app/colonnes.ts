// Règles d'affichage des personnes (Alice, 01/12/2026) appliquées à la colonne « Responsable » des vrais tableaux
// « Recrutements » (en cours et terminés), le temps que le proto est affiché : la cellule est remplacée à l'ouverture
// et remise à l'origine à la fermeture, pour ne pas toucher aux autres stories ni au code de l'application.
// Exception à la règle « les stories n'importent pas les features » : c'est le seul moyen de changer cette colonne
// sans modifier l'application (à voir avec Lucas, consigné dans NOTES.md).

import type { Component } from 'vue'
// eslint-disable-next-line no-restricted-imports -- proto : remplace une cellule du vrai tableau, voir plus haut
import { RECRUTEMENTS_ACTIFS_COLUMNS, RECRUTEMENTS_ARCHIVES_COLUMNS } from '@/features/recrutements/columns'
import PublicationRecrutementCell from './PublicationRecrutementCell.vue'
import ResponsablesRecrutementCell from './ResponsablesRecrutementCell.vue'

const TABLEAUX = [RECRUTEMENTS_ACTIFS_COLUMNS, RECRUTEMENTS_ARCHIVES_COLUMNS] as { id: string, minWidth?: string, cellComponent?: Component }[][]

// La liste « en cours » redessine cette colonne elle-même (emplacement `cell-responsables`, pour son bouton « Assigner
// un responsable » quand il n'y en a pas) : on renomme la colonne pour que notre cellule s'affiche. Ce bouton n'est
// donc plus visible dans le proto, où un recrutement a toujours un responsable.
const ID_PROTO = 'responsables-proto'

export function appliquerColonnes(): () => void {
  // « Publication terminée » sous le nombre de jours (Alice, 04/12/2026).
  const publication = (RECRUTEMENTS_ACTIFS_COLUMNS as { id: string, cellComponent?: Component }[]).find(c => c.id === 'date_publication')
  const cellulePublication = publication?.cellComponent
  if (publication) {
    publication.cellComponent = PublicationRecrutementCell
  }
  const origines = TABLEAUX.map(colonnes => colonnes.find(c => c.id === 'responsables'))
    .filter(c => c !== undefined)
    .map(c => ({ colonne: c, cellule: c.cellComponent, largeur: c.minWidth }))
  for (const { colonne } of origines) {
    colonne.cellComponent = ResponsablesRecrutementCell
    colonne.id = ID_PROTO
    // Au moins la largeur des autres colonnes de personnes (15rem, Alice, 01/12/2026) : ce tableau large comprime
    // une simple largeur.
    colonne.minWidth = '15rem'
  }
  return () => {
    if (publication) {
      publication.cellComponent = cellulePublication
    }
    for (const { colonne, cellule, largeur } of origines) {
      colonne.cellComponent = cellule
      colonne.id = 'responsables'
      colonne.minWidth = largeur
    }
  }
}
