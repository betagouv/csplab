import { marianne } from '../../shared/gabarit'

const POLICE = 'font-family:Marianne,Arial,sans-serif;'

export const enteteInstitutionnelle = `<table role="presentation" cellpadding="0" cellspacing="0" border="0">
<tr>
<td valign="middle" style="padding-right:24px;">
${marianne(41, 15)}
<p class="texte" style="margin:4px 0;${POLICE}font-size:16px;line-height:17px;font-weight:bold;text-transform:uppercase;color:#161616;">République<br>Française</p>
<p class="texte" style="margin:0;font-family:Georgia,serif;font-size:12px;line-height:14px;font-style:italic;color:#161616;">Liberté<br>Égalité<br>Fraternité</p>
</td>
<td valign="middle">
<p class="texte" style="margin:0;${POLICE}font-size:20px;line-height:28px;font-weight:bold;color:#161616;">CSPLab</p>
</td>
</tr>
</table>`
