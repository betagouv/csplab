import { marianne } from '../../shared/gabarit'

const POLICE = 'font-family:Marianne,Arial,sans-serif;'

export const enteteCompacte = `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
<tr>
<td width="41" valign="middle" style="padding-right:8px;">${marianne(41, 15)}</td>
<td valign="middle">
<p class="texte" style="margin:0;${POLICE}font-size:12px;line-height:16px;font-weight:bold;text-transform:uppercase;color:#161616;">République Française</p>
</td>
<td align="right" valign="middle">
<p class="texte" style="margin:0;${POLICE}font-size:16px;line-height:24px;font-weight:bold;color:#161616;">CSPLab</p>
</td>
</tr>
</table>`
