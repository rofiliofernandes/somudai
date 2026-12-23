import { H, LegalPage, P } from '../src/components/LegalPage';
import { GRIEVANCE_EMAIL } from '../src/config/site';

// DRAFT for the founder to review before launch.
export default function CommunityGuidelines() {
  return (
    <LegalPage title="Community guidelines">
      <P>Draft for review. Somudai is for people taking part in public life near them. These guidelines keep it calm, honest and useful for everyone.</P>

      <H>Be a real person</H>
      <P>Every number on Somudai is a real person. Use one account, and only Tap for yourself. Don't use other accounts or automated tools to change a count.</P>

      <H>Tap honestly</H>
      <P>"I'm joining" means you plan to be part of an action. "I stand with this" means you support a stance. Tap only when you mean it, and Undo if you change your mind.</P>

      <H>Respect people on every side</H>
      <P>Somudai hosts civic and political matters but never takes sides. People here will disagree. Keep it about the matter, not the person.</P>

      <H>Keep it safe and lawful</H>
      <P>Matters on Somudai must not encourage violence, hatred or harassment, target private individuals, or break the law.</P>

      <H>Keep it accurate</H>
      <P>Posts should describe a matter truthfully: what it is, where, when and who is organising it.</P>

      <H>If something is wrong</H>
      <P>If a post breaks these guidelines or is inaccurate, write to {GRIEVANCE_EMAIL} with a link to it. We read every message.</P>
    </LegalPage>
  );
}
