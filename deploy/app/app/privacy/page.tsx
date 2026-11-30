// Public page: TikTok and Meta developer apps require a Privacy Policy URL (https://app.<domain>/privacy).
export const metadata = { title: 'Privacy Policy · Dan Autopilot' };

export default function Privacy() {
  return (
    <main className="legal">
      <h1>Privacy Policy</h1>
      <p>Dan Autopilot is a private publishing tool used only by Dan Mejia&apos;s own team to schedule videos to Dan&apos;s own YouTube, Instagram and TikTok accounts. It has no public users and no sign-up.</p>
      <h2>What we access</h2>
      <p>When Dan connects his accounts through our self-hosted Postiz instance, the platforms give us access tokens limited to the permissions Dan approves: reading basic profile information (name, avatar, handle) and publishing videos he has approved. We do not read messages, followers&apos; data or other people&apos;s content.</p>
      <h2>How we use it</h2>
      <p>Tokens are used only to upload and publish Dan&apos;s own videos at the times he chooses, and to read back whether a post was published. They are stored encrypted on our own server and never sold or shared.</p>
      <h2>Deleting data</h2>
      <p>Disconnecting a channel in Postiz, or revoking the app in the platform&apos;s settings, deletes our access immediately. To request deletion of anything else, contact the account owner through the channel&apos;s public contact details.</p>
    </main>
  );
}
