import type { APIRoute } from 'astro'
import { relay } from '../../../lib/django'

export const GET: APIRoute = ({ request, url }) => relay(request, `/offres/structures/employeurs.json${url.search}`)
