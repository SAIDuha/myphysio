# Relier WhatsApp à MyPhysio, avec le numéro d'essai de Meta

Meta prête un numéro d'essai gratuit. Il parle avec 5 téléphones au plus, que vous déclarez. Pas de carte SIM, pas de carte bancaire.

## 1. Mettre MyPhysio en ligne

Voir README.md, « Mettre en ligne sur Render ».

## 2. Créer l'application Meta

1. Sur developers.facebook.com, inscrivez-vous comme développeur, puis **Create App**.
2. Nom : MyPhysio. Cas d'usage : **Connect with customers through WhatsApp**.
3. Créez un portefeuille d'entreprise (pour l'essai, le vôtre suffit), puis **Create app**.
4. **Start using the API**, puis **API Setup**. Notez le numéro d'essai, son **Phone number ID** et l'identifiant du compte WhatsApp.
5. Dans le champ **To**, ajoutez votre numéro et tapez le code reçu sur WhatsApp.
6. **Send message** : vous devez recevoir un message d'essai.

## 3. Les réglages sur Render

Dans le service myphysio, **Environment**, ajoutez :

| Réglage | Valeur |
|---|---|
| `WHATSAPP_NUMERO` | le numéro d'essai, sans + ni espace : `15551234567` |
| `WHATSAPP_NUMERO_ID` | Phone number ID |
| `WHATSAPP_COMPTE_ID` | identifiant du compte WhatsApp |
| `WHATSAPP_JETON` | le jeton (voir dessous) |
| `WHATSAPP_SECRET_APP` | App settings, Basic, **App secret** |

Le jeton : **Generate access token** dans API Setup va le plus vite, mais il est temporaire. Pour un jeton qui dure : Business Settings, **System users**, **Add+** avec le rôle **Admin** (avec Employé, Meta refuse les réponses), **Assign Assets** (l'application avec **Manage app**, le compte WhatsApp avec **Manage WhatsApp Business accounts**), puis **Generate token** avec `whatsapp_business_messaging` et `whatsapp_business_management`.

## 4. Brancher

1. Dans MyPhysio, ajoutez `/admin` à la fin de l'adresse. La page donne l'URL de rappel et le jeton de vérification.
2. Chez Meta, **Configuration** : collez les deux, validez, puis abonnez-vous à **messages**.
3. Revenez dans MyPhysio : un code PIN de 6 chiffres, puis **Vérifier et activer**. Si seule l'activation du numéro d'essai est refusée, continuez.
4. Chez Meta, App settings, Basic : icône `pour-meta/icone-1024.png`, confidentialité `https://votre-adresse/confidentialite`, suppression `https://votre-adresse/suppression`. Puis **Publish**.

## 5. Tester

1. Dans MyPhysio, validez 3 exercices, créez un patient à votre prénom, donnez-lui le programme.
2. Scannez le QR code avec le téléphone déclaré, envoyez le message : le lien arrive.
3. Écrivez ensuite « salut » : un nouveau lien arrive.

## Si ça ne marche pas

| Ce que vous voyez | Quoi faire |
|---|---|
| Meta refuse l'URL de rappel | ouvrez d'abord MyPhysio pour le réveiller, puis revalidez |
| « Dernier envoi refusé : ajoutez le numéro du destinataire » | ajoutez votre téléphone dans **To** |
| « Le jeton n'est pas bon ou a expiré » | refaites un jeton et remplacez-le sur Render |
| « Aucun message reçu » | abonnement à messages, puis application Meta publiée |

## Pour les vrais patients

Il faudra un numéro à Amine, qui reçoit un SMS ou un appel et n'est pas déjà sur WhatsApp, un jeton permanent, et un hébergeur certifié HDS. Le message ne contient jamais ni prénom, ni exercice, ni douleur.
