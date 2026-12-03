import type { APIRoute } from 'astro'
import { relay } from '../../lib/django'

export const GET: APIRoute = ({ request }) => relay(request, '/offres/structures.json')
