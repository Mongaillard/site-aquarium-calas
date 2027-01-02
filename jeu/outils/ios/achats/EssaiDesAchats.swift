// ---------------------------------------------------------------------------
// De vrais achats, de bout en bout, dans l'iPhone simulé : les boutons de la
// boutique du jeu, le pont natif (@capgo/native-purchases), StoreKit 2 — et,
// au bout, le magasin d'essai d'Apple (Achats.storekit) à la place de l'App
// Store. Rien n'est payé ; tout le reste est ce que vivra un joueur.
//
// Lancé par la compilation automatique (.github/workflows/application-ios.yml,
// « achats »). La moitié « page » de l'essai est page.js.
// ---------------------------------------------------------------------------
import StoreKit
import StoreKitTest
import UIKit
import WebKit
import XCTest

/// Ce que la page dit d'elle-même (page.js, `etat`).
private struct Etat: Decodable {
    let ouvertes: Bool
    let simulees: Bool
    let muet: Bool
    let edition: String?
    let prix: [String: String?]
    let couronnes: Int
    let transactions: [String]
    let offrePrise: Bool
    let troupes: [String]
    let coffres: Int
    let lots: [String]
    let annonce: String
    let texte: String
}

private struct Echec: Error, CustomStringConvertible { let description: String }

@MainActor
final class EssaiDesAchats: XCTestCase {
    private var magasin: SKTestSession!
    private var page: WKWebView!

    override func setUp() async throws {
        continueAfterFailure = false
        let fichier = try XCTUnwrap(Bundle(for: EssaiDesAchats.self).url(forResource: "Achats", withExtension: "storekit"))
        magasin = try SKTestSession(contentsOf: fichier)
        magasin.resetToDefaultState()
        magasin.clearTransactions()
        magasin.disableDialogs = true
        magasin.storefront = "FRA"
        magasin.locale = Locale(identifier: "fr_FR")
        // Le magasin d'essai d'abord, sans le jeu : s'il ne répond pas, ce n'est pas la boutique qui est en cause.
        try await jusqua("le magasin d'essai d'Apple connaît les six produits (iOS \(UIDevice.current.systemVersion))", 20) {
            try await Product.products(for: ["couronnes.poignee", "couronnes.bourse", "couronnes.coffret", "couronnes.tresor", "couronnes.butin", "offre.bienvenue"]).count == 6
        }
        page = try await vueWeb()
        // Un joueur neuf, et le jeu relancé : il ouvre ses ventes devant le magasin d'essai.
        try await jusqua("la page est prête", 90) { try await self.vrai("return !!window.__essaiAchats") }
        _ = try await vrai("return window.__essaiAchats.effacer()")
        try await relancer()
    }

    override func tearDown() async throws {
        magasin?.clearTransactions()
        magasin = nil
    }

    // --- Ce que vit un joueur -----------------------------------------------------------

    /// Les prix du magasin, en français ; un lot acheté, livré, clos ; et le même lot, une seconde fois.
    func test1AcheterDeuxFois() async throws {
        let vitrine = try await etat()
        XCTAssertEqual(vitrine.edition, "magasin")
        XCTAssertFalse(vitrine.simulees, "l'application ne doit jamais ouvrir le guichet simulé")
        for (produit, prix) in ["couronnes.poignee": "0,99", "couronnes.bourse": "4,99", "couronnes.coffret": "9,99", "couronnes.tresor": "19,99", "couronnes.butin": "49,99", "offre.bienvenue": "2,99"] {
            let dit = (vitrine.prix[produit] ?? nil) ?? "rien"
            XCTAssertTrue(dit.contains(prix) && dit.contains("€"), "\(produit) : \(dit)")
        }
        XCTAssertEqual(vitrine.lots.count, 5, "cinq lots en vitrine : \(vitrine.lots)")
        XCTAssertEqual(vitrine.coffres, 3, "trois coffres surprise pour un compte français")
        try await capturer("5-boutique")

        try await acheter("poignee")
        // (Livrer, ranger, clore chez Apple, puis le dire : l'annonce vient un instant après les Couronnes.)
        _ = try await jusquaVoir("les 100 Couronnes sont livrées, et l'écran le dit") { $0.couronnes == 100 && $0.annonce.contains("100") }
        try await toutEstClos()
        try await capturer("6-achat-livre")

        try await acheter("poignee")
        let deux = try await jusquaVoir("le second lot aussi") { $0.couronnes == 200 }
        XCTAssertEqual(Set(deux.transactions).count, 2)
        XCTAssertEqual(magasin.allTransactions().count, 2)
        try await toutEstClos()

        // Le même téléphone, avec un compte belge : les Couronnes se vendent, les coffres surprise ne se montrent plus.
        magasin.storefront = "BEL"
        try await relancer()
        let belge = try await jusquaVoir("un compte belge n'a pas de coffre surprise") { $0.coffres == 0 && $0.lots.count == 5 }
        XCTAssertEqual(belge.couronnes, 200)
    }

    /// Un enfant achète, un parent accepte plus tard : rien avant, tout après.
    func test2AccordDUnParent() async throws {
        magasin.askToBuyEnabled = true
        try await acheter("bourse")
        let attente = try await jusquaVoir("l'écran dit que l'achat attend") { !$0.annonce.isEmpty && !$0.annonce.contains("en cours") }
        XCTAssertEqual(attente.couronnes, 0, "rien n'est livré avant l'accord : \(attente.annonce)")
        let demande = try XCTUnwrap(magasin.allTransactions().first)
        try magasin.approveAskToBuyTransaction(identifier: demande.identifier)
        _ = try await jusquaVoir("l'accord donné, les 550 Couronnes arrivent toutes seules") { $0.couronnes == 550 }
        try await toutEstClos()
        magasin.askToBuyEnabled = false
    }

    /// Le paiement est parti, puis le jeu s'est arrêté avant de livrer : au lancement suivant, tout est là, une seule fois.
    func test3ArretAvantDeLivrer() async throws {
        // (Une autre page de l'application : plus de jeu pour recevoir l'achat.)
        _ = try await page.evaluateJavaScript("location.href = 'confidentialite.html'; true")
        try await jusqua("le jeu n'est plus là", 30) { try await self.vrai("return !window.__essaiAchats && document.readyState === 'complete'") }
        _ = try await magasin.buyProduct(identifier: "couronnes.coffret")
        try await pause(2)
        try await relancer(depuisZero: true)
        _ = try await jusquaVoir("l'achat en souffrance est livré au lancement") { $0.couronnes == 1200 }
        try await toutEstClos()
        try await relancer()
        let encore = try await etat()
        XCTAssertEqual(encore.couronnes, 1200, "… et une seule fois")
    }

    /// Application réinstallée : « Restaurer mes achats » rend l'offre et les Couronnes payées, pas ce qui a été remboursé.
    func test4RestaurerApresReinstallation() async throws {
        _ = try await magasin.buyProduct(identifier: "offre.bienvenue")
        _ = try await jusquaVoir("l'offre est livrée") { $0.couronnes == 300 && $0.offrePrise && $0.troupes.contains("triton") }
        try await relancer()
        try await acheter("poignee")
        _ = try await jusquaVoir("le lot aussi") { $0.couronnes == 400 }
        try await acheter("tresor")
        _ = try await jusquaVoir("et un gros lot") { $0.couronnes == 3000 }
        try await toutEstClos()
        let gros = try XCTUnwrap(magasin.allTransactions().first { $0.productIdentifier == "couronnes.tresor" })
        try magasin.refundTransaction(identifier: gros.identifier)
        try await pause(1)

        _ = try await vrai("return window.__essaiAchats.effacer()")
        try await relancer()
        let vide = try await etat()
        XCTAssertEqual(vide.couronnes, 0)
        XCTAssertFalse(vide.troupes.contains("triton"))
        try await toucher("restaurerAchats")
        let rendu = try await jusquaVoir("le magasin a répondu") { !$0.annonce.isEmpty && !$0.annonce.contains("Recherche") }
        XCTAssertTrue(rendu.troupes.contains("triton") && rendu.offrePrise, "l'offre revient : \(rendu.annonce)")
        XCTAssertEqual(rendu.couronnes, 400, "les Couronnes payées reviennent, pas le lot remboursé : \(rendu.annonce)")
        try await capturer("7-achats-restaures")
        try await toucher("restaurerAchats")
        try await pause(3)
        let encore = try await etat()
        XCTAssertEqual(encore.couronnes, 400, "… et une seule fois")
    }

    // --- Les gestes ---------------------------------------------------------------------

    private func acheter(_ lot: String) async throws { try await toucher("acheterLot", lot) }

    private func toucher(_ act: String, _ arg: String = "") async throws {
        _ = try await vrai("return window.__essaiAchats.boutique()")
        try await jusqua("le bouton \(act) \(arg) répond", 20) {
            try await self.vrai("return window.__essaiAchats.toucher(act, arg)", ["act": act, "arg": arg])
        }
    }

    /// Relance la page, comme un nouveau lancement du jeu, et attend que la boutique ait ses prix.
    private func relancer(depuisZero: Bool = false) async throws {
        if depuisZero {
            page.load(URLRequest(url: adresse))
        } else {
            _ = try await page.evaluateJavaScript("window.__essaiAchats = undefined; location.reload(); true")
        }
        try await jusqua("la page est revenue", 90) { try await self.vrai("return !!window.__essaiAchats") }
        _ = try await vrai("return window.__essaiAchats.boutique()")
        _ = try await jusquaVoir("la boutique a ses prix", 60) { $0.ouvertes && !$0.muet && $0.lots.count == 5 }
    }

    /// Plus rien en souffrance chez Apple : chaque achat livré est clos.
    private func toutEstClos() async throws {
        try await jusqua("tout est clos auprès de StoreKit", 20) {
            for await _ in Transaction.unfinished { return false }
            return true
        }
    }

    // --- Les outils ----------------------------------------------------------------------

    private var adresse = URL(string: "capacitor://localhost")!

    private func vueWeb() async throws -> WKWebView {
        for _ in 0..<60 {
            let fenetres = UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }.flatMap { $0.windows }
            for f in fenetres { if let v = chercher(f) { if let u = v.url, u.scheme == "capacitor" { adresse = u }; return v } }
            try await pause(1)
        }
        throw Echec(description: "aucune vue web dans l'application")
    }

    private func chercher(_ vue: UIView) -> WKWebView? {
        if let web = vue as? WKWebView { return web }
        for v in vue.subviews { if let web = chercher(v) { return web } }
        return nil
    }

    private func vrai(_ code: String, _ arguments: [String: Any] = [:]) async throws -> Bool {
        let r = try await page.callAsyncJavaScript(code, arguments: arguments, in: nil, contentWorld: .page)
        return (r as? Bool) ?? false
    }

    private func etat() async throws -> Etat {
        let r = try await page.callAsyncJavaScript("return window.__essaiAchats.etat()", arguments: [:], in: nil, contentWorld: .page)
        guard let texte = r as? String else { throw Echec(description: "la page ne dit pas son état") }
        return try JSONDecoder().decode(Etat.self, from: Data(texte.utf8))
    }

    private func pause(_ secondes: Double) async throws { try await Task.sleep(nanoseconds: UInt64(secondes * 1_000_000_000)) }

    /// Attend que `condition` soit vraie ; une erreur en chemin (la page se recharge) vaut « pas encore ».
    private func jusqua(_ quoi: String, _ secondes: Int = 40, _ condition: () async throws -> Bool) async throws {
        var derniere = ""
        for _ in 0..<(secondes * 2) {
            do { if try await condition() { print("ESSAI-ACHATS ok : \(quoi)"); return } } catch { derniere = "\(error)" }
            try await pause(0.5)
        }
        throw Echec(description: "attendu en vain (\(secondes) s) : \(quoi). \(derniere)")
    }

    @discardableResult
    private func jusquaVoir(_ quoi: String, _ secondes: Int = 40, _ condition: (Etat) -> Bool) async throws -> Etat {
        var dernier: Etat?
        for _ in 0..<(secondes * 2) {
            if let e = try? await etat() {
                dernier = e
                if condition(e) { print("ESSAI-ACHATS ok : \(quoi)"); return e }
            }
            try await pause(0.5)
        }
        throw Echec(description: "attendu en vain (\(secondes) s) : \(quoi). Dernier état : \(dernier.map { "\($0)" } ?? "aucun")")
    }

    /// Une image de la page, dans le dossier que donne la compilation automatique (TEST_RUNNER_CAPTURES).
    private func capturer(_ nom: String) async throws {
        guard let dossier = ProcessInfo.processInfo.environment["CAPTURES"] else { return }
        let image = try await page.takeSnapshot(configuration: nil)
        try image.pngData()?.write(to: URL(fileURLWithPath: dossier).appendingPathComponent("\(nom).png"))
    }
}
